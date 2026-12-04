# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Continental fragments on the planet's sea floor (ADR-0189, package 3).

Slivers of continental crust rifted off a passive coast and carried seaward as the ocean
opened (Zealandia with Lord Howe, Campbell, the Falkland plateau, Rockall, Exmouth, the
Tasman rises, Flemish Cap, Galicia, Jan Mayen). A fragment is the fragment's own crust:
where its weight is full it replaces the floor down to its top with banks and troughs of
its own, so the fabric under it goes, and it never deepens the floor. Its draws use the
sea-floor stage seed (``planet.sea-floor``); each fragment has its own stream, and every
value of a draw is drawn before the mesh is read, so two meshes draw the same fragments
but for draws at a gate's edge. Depths are positive down (m).

Fragments come after the shallow basins and before the hotspot tracks
(``planet_sea_floor``): the fabric is drawn before them, and a track that crosses a
fragment lifts it as it lifts any floor.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_sea_fabric import RidgeFrame, smoothstep
from map_maker.terrain.pipeline.planet_sea_features import (
    PLATEAU_FADE_M,
    PLATEAU_FADE_NODES,
    plateau_half_lift,
    plateau_massifs,
    rotate_about,
    towards_axis,
)

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]

# Earth's 14 submerged continental parts over 5,000 km2 (km2, largest first: Zealandia
# with Lord Howe, Campbell, the Falkland plateau, Rockall, Exmouth, the South Tasman Rise,
# Naturaliste, Flemish Cap, Galicia, Wallaby, the Macquarie edge, Voring, the East Tasman
# plateau, Jan Mayen) on its 260 M km2 of far sea, past the shelf edge by 200 km or more
# (ETOPO 2022 without a Seton age). Their number per area of far sea gives the count, the
# fraction rounded by a draw; their areas in rank order (repeating past 14) give the
# areas, scaled so that their sum is FRAGMENT_SHARE of the far sea. The rule's far sea is
# the sea at least FRAGMENT_FAR_M from land (the tracks' measure): 267.46 M km2 on a drawn
# world of 6,000 km radius at 3.2M nodes, where the far sea past the shelf edge is
# 277.04 M km2. FRAGMENT_SHARE is fitted to Earth's share, 1.63 % (4.23 M km2 of 260 M
# km2), of the area with weight over 0.5 in the far sea past the shelf edge: there, over
# its own seed and 20 sea seeds, 0.024 gives a median of 1.64 % (1.25 to 1.92 %), where
# 0.0163, Earth's share as the nominal sum, gives 1.17 %: a fragment's flanks fade out
# below weight 0.5, and part of its area lies within 200 km past the shelf edge.
FRAGMENT_AREAS_KM2 = (
    2487981, 424912, 347411, 200909, 173847, 131908, 108105, 91387, 69425, 66592, 58374,
    33013, 22528, 17002,
)
FRAGMENT_PER_M2 = 14 / 260e12
FRAGMENT_SHARE = 0.024
FRAGMENT_FAR_M = 400e3
# A fragment rifts off a passive coast (margin kind under FRAGMENT_PASSIVE) of a land part
# over FRAGMENT_PARENT_M2 where the floor at the coast is older than FRAGMENT_COAST_AGE_MYR
# (rifted long ago). A draw is a point on the sphere moved to the nearest such coastline
# within FRAGMENT_COAST_REACH_M (else refused). The fragment's centre is carried from the coast
# along the flow line of the coast's ridge pair towards the axis by a gap, log-normal
# through FRAGMENT_GAP_M at its 10th, 50th and 90th percentile (Earth's gaps between such
# parts and their parent coasts), plus half its short axis. It must lie at sea, as far
# from any land as half its short axis and the far end of the coast fade (FRAGMENT_FADE_M),
# on the coast's flank (pair and side), on floor younger than at the coast, short of the
# axis by half its short axis and FRAGMENT_AXIS_M, and off any earlier fragment (weight
# under FRAGMENT_APART); else the draw is refused. Standing off the coast keeps its near
# edge past the fade: placed nearer, on a drawn world of 6,000 km radius at 3.2M nodes over
# its own seed and 20 sea seeds, the area with weight over 0.5 was half the nominal area at
# the median fragment and none for a tenth of them; standing off, it is 0.64 / 0.82 / 0.95
# of the nominal area (p10 / p50 / p90 of 303 fragments) and none is left without it.
FRAGMENT_PASSIVE = 0.1
FRAGMENT_PARENT_M2 = 1e12
FRAGMENT_COAST_AGE_MYR = 30.0
FRAGMENT_COAST_REACH_M = 300e3
FRAGMENT_GAP_M = (220e3, 420e3, 1300e3)
FRAGMENT_AXIS_M = 150e3
FRAGMENT_APART = 0.05
# Its shape: FRAGMENT_MASSIFS massifs (the plateaus' builder) of equal-area radius from its
# area, laid out long along the isochron by an aspect FRAGMENT_ASPECT (log-uniform), each
# massif stretched by the aspect to FRAGMENT_MASSIF_POWER with a log-normal scatter
# FRAGMENT_MASSIF_SCATTER and turned by a normal FRAGMENT_TURN (rad); its top
# FRAGMENT_TOP_M below sea level, the lower massifs deeper by their height share as a
# plateau's, with banks and troughs of FRAGMENT_RELIEF_M rms and no taper. No Earth figure
# for a fragment's top relief is on record: the amplitude is judged by eye, and set so
# that the top is less rough between neighbouring nodes than the floor beside it where
# that floor is rough (on a drawn world at 3.2M nodes, neighbour steps p50 / p90 of 2.7 /
# 7.3 m/km on the cores against 4.0 / 20 m/km on the open floor within 300 km; the
# plateaus' 600 m gives a p90 over the floor's); whatever it lifts stays at least
# FRAGMENT_SHALLOWEST_M deep, so it makes no floor shallower than 200 m; faded in from the
# coast over FRAGMENT_FADE_M.
FRAGMENT_MASSIFS = (2, 5)
FRAGMENT_ASPECT = (1.6, 3.2)
FRAGMENT_MASSIF_POWER = 0.7
FRAGMENT_MASSIF_SCATTER = 0.15
FRAGMENT_TURN = 0.25
FRAGMENT_TOP_M = (900.0, 2700.0)
FRAGMENT_RELIEF_M = 150.0
FRAGMENT_SHALLOWEST_M = 300.0
FRAGMENT_FADE_M = (100e3, 200e3)
FRAGMENT_STREAM = 0x3401
FRAGMENT_MAX_DRAWS = 2000


@dataclass(frozen=True, slots=True)
class Fragment:
    """One continental fragment: its centre and parent coast (unit vectors), its area
    (m2), aspect, gap to the coast (m) and top (m below sea level); the nodes it covers
    and its weight there (0..1)."""

    centre: F64
    coast: F64
    area_m2: float
    aspect: float
    gap_m: float
    top_m: float
    nodes: I64
    weight: F64


def fragment_areas_m2(far_m2: float, count: int) -> F64:
    """Earth's areas in rank order for ``count`` fragments, summing to FRAGMENT_SHARE of
    ``far_m2``."""
    ranked = np.resize(np.asarray(FRAGMENT_AREAS_KM2, dtype=np.float64), count)
    return ranked * FRAGMENT_SHARE * far_m2 / max(float(ranked.sum()), 1.0)


def parent_coasts(
    mesh: SphereMesh, unit: F64, water: B, frame: RidgeFrame, kind: F64, part_m2: F64
) -> tuple[I64, F64]:
    """Sea nodes beside a land part over FRAGMENT_PARENT_M2, on a passive margin, on floor
    older than FRAGMENT_COAST_AGE_MYR, and the coastline beside each (unit vectors, midway
    to its land neighbours). Two meshes place the coastline alike far better than their
    coast nodes, which stand up to a node spacing off it."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    beside = water[src] & ~water[mesh.nbr]
    parent = np.zeros(mesh.size)
    np.maximum.at(parent, src[beside], part_m2[mesh.nbr[beside]])
    coasts = np.flatnonzero(
        water & (parent > FRAGMENT_PARENT_M2) & (kind < FRAGMENT_PASSIVE)
        & (frame.age_myr > FRAGMENT_COAST_AGE_MYR)
    )
    land_side = np.zeros((mesh.size, 3))
    np.add.at(land_side, src[beside], unit[mesh.nbr[beside]])
    shore = unit[coasts] + land_side[coasts] / np.bincount(
        src[beside], minlength=mesh.size
    )[coasts, None]
    return coasts, shore / np.linalg.norm(shore, axis=1)[:, None]


def continental_fragments(
    mesh: SphereMesh,
    water: B,
    depth: F64,
    frame: RidgeFrame | None,
    coast_m: F64,
    kind: F64,
    part_m2: F64,
    kept: F64,
    sea_seed: int,
) -> tuple[F64, tuple[Fragment, ...], dict[str, int]]:
    """The floor with continental fragments (none without a ridge frame), the fragments,
    and why draws were refused.

    ``kind`` is the margin type (0 passive, 1 active) and ``part_m2`` the land part's
    area (0 at sea). The floor is lifted by the plateaus' builder towards each massif's
    top and its relief, never above FRAGMENT_SHALLOWEST_M, the largest lift of all
    fragments' scaled by ``kept``; land is untouched. ``refused`` counts refused draws by
    reason and fragments that found no place in FRAGMENT_MAX_DRAWS ("not placed").
    """
    refused: dict[str, int] = {}
    if frame is None:
        return depth.copy(), (), refused
    far_m2 = float(mesh.area_m2[water & (coast_m >= FRAGMENT_FAR_M)].sum())
    expected = FRAGMENT_PER_M2 * far_m2
    count = int(expected) + int(
        np.random.default_rng([sea_seed, FRAGMENT_STREAM]).random() < expected % 1
    )
    unit = mesh.xyz / np.linalg.norm(mesh.xyz, axis=1)[:, None]
    coasts, shore = parent_coasts(mesh, unit, water, frame, kind, part_m2)
    if not count or not len(coasts):
        return depth.copy(), (), refused
    tree = KDTree(unit)
    coast_tree = KDTree(shore)
    radius = mesh.radius_m
    reach = 2 * np.sin(FRAGMENT_COAST_REACH_M / radius / 2)
    fade = max(PLATEAU_FADE_M, PLATEAU_FADE_NODES * float(np.sqrt(mesh.area_m2.mean())))
    mu = np.log(FRAGMENT_GAP_M[1])
    sigma = (np.log(FRAGMENT_GAP_M[2]) - np.log(FRAGMENT_GAP_M[0])) / (2 * 1.2816)
    lift = np.zeros(mesh.size)
    weight = np.zeros(mesh.size)
    fragments: list[Fragment] = []
    for k, area in enumerate(map(float, fragment_areas_m2(far_m2, count))):
        for draw in range(FRAGMENT_MAX_DRAWS):
            rng = np.random.default_rng([sea_seed, FRAGMENT_STREAM, k, draw])
            point = rng.standard_normal(3)
            point /= np.linalg.norm(point)
            aspect = float(np.exp(rng.uniform(*np.log(FRAGMENT_ASPECT))))
            gap = float(np.exp(rng.normal(mu, sigma)))
            top = float(rng.uniform(*FRAGMENT_TOP_M))
            massif_count = int(rng.integers(FRAGMENT_MASSIFS[0], FRAGMENT_MASSIFS[1] + 1))
            size = float(np.sqrt(area / np.pi))
            half_short = size / np.sqrt(aspect)
            apart, near = coast_tree.query(point)
            if apart > reach:
                refused["far from a passive coast"] = refused.get("far from a passive coast", 0) + 1
                continue
            i = int(coasts[int(near)])
            pole = frame.pole[i] / np.linalg.norm(frame.pole[i])
            side = 1.0 if frame.across_m[i] >= 0 else -1.0
            scale = radius * max(np.sqrt(max(1 - float(unit[i] @ pole) ** 2, 0.0)), 0.2)
            towards = towards_axis(tree, frame, unit[i], pole, scale)
            centre = rotate_about(unit[i], pole, towards * (gap + half_short) / scale)
            j = int(tree.query(centre)[1])
            why = (
                "land" if not water[j]
                else "at the coast" if coast_m[j] < half_short + FRAGMENT_FADE_M[1]
                else "other flank" if frame.pair[j] != frame.pair[i]
                or frame.across_m[j] * side <= 0
                else "older floor" if frame.age_myr[j] >= frame.age_myr[i]
                else "near the axis" if abs(frame.across_m[j]) <= half_short + FRAGMENT_AXIS_M
                else "on a fragment" if weight[j] >= FRAGMENT_APART
                else ""
            )
            if why:
                refused[why] = refused.get(why, 0) + 1
                continue
            # The rest of the draw: the layout (its axis limit clamps values, it draws
            # alike), and each massif stretched along the isochron and turned a little.
            layout = plateau_massifs(
                rng, size, massif_count, aspect, abs(float(frame.across_m[j])) - FRAGMENT_AXIS_M
            )
            stretch = aspect**FRAGMENT_MASSIF_POWER * np.exp(
                rng.normal(0.0, FRAGMENT_MASSIF_SCATTER, massif_count)
            )
            turns = rng.normal(0.0, FRAGMENT_TURN, massif_count)
            massifs = [
                (m[0], m[1], m[2], float(s), float(t), m[5], m[6])
                for m, s, t in zip(layout, stretch, turns, strict=True)
            ]
            half = (centre, pole, towards, side, float(frame.pair[i]))
            idx, up, w = plateau_half_lift(
                unit, tree, radius, water, depth, frame, half, massifs, top,
                np.zeros(massif_count), sea_seed, fade, relief_m=FRAGMENT_RELIEF_M,
            )
            faded = smoothstep(coast_m[idx], *FRAGMENT_FADE_M)
            up = np.minimum(up, np.maximum(depth[idx] - FRAGMENT_SHALLOWEST_M, 0.0))
            w = w * faded
            lift[idx] = np.maximum(lift[idx], up * faded)
            weight[idx] = np.maximum(weight[idx], w)
            on = w > 0
            fragments.append(Fragment(
                centre, unit[i], area, aspect, gap, top, idx[on], w[on]
            ))
            break
        else:
            refused["not placed"] = refused.get("not placed", 0) + 1
    return depth - np.where(water, kept * lift, 0.0), tuple(fragments), refused
