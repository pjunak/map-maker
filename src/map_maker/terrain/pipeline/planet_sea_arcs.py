# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Island arcs on the planet's sea floor (ADR-0189, package 3).

Behind an ocean-ocean trench, on the overriding plate, stands the frontal arc (Mariana,
Tonga, Izu-Bonin); past the back-arc basin behind it stands the remnant arc, the older
arc the basin split off (the West Mariana, Lau and Kyushu-Palau ridges). Both are ridges
under water here: whatever they lift stays at least ARC_SHALLOWEST_M deep, so they make no
land and nothing shallower than 200 m, and the volcanism stage stands the islands. A ridge
lifts the floor towards its top, ``weight * max(depth - top, 0)``, and never deepens it.
Its noise fields use the sea-floor stage seed (``planet.sea-floor``) with offsets of their
own (ARC_SEED_*). Depths are positive down (m).

Arcs come after the shallow basins and before the continental fragments
(``planet_sea_floor``): the fabric is drawn before them, as before every step that lifts
floor towards a top.
"""

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_sea_fabric import smoothstep
from map_maker.terrain.pipeline.planet_sea_features import back_arc_weight
from map_maker.terrain.pipeline.planet_sea_margins import sphere_noise
from map_maker.terrain.pipeline.planet_tectonics import Tectonics

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

# Earth's arcs, profiled from the deepest trench nodes to the overriding plate at Mariana,
# Izu-Bonin, Tonga, Kermadec, the western Aleutians, South Sandwich and the New Hebrides
# (one profile per 50 km, 10 km steps): the frontal arc's crest stands 120 to 210 km
# behind the trench axis (median about 150), its top 0.4 to 1.9 km below sea level (site
# medians of the profiles; the islands stand above), its full width at half height 70 to
# 220 km (median 110). The frontal arc stands where the ocean-ocean trench does (its gate,
# ``ocean_trench_gate``, which is 0 within 150 km of land), its crest ARC_BEHIND_M behind
# the boundary, ARC_BEHIND_SPREAD_M nearer or farther with a field of ARC_POSITION_M
# features, so about 150 km behind the trench axis, which lies 40 km on the other side;
# ARC_HALF_WIDTH_M at half height; lumps along strike from ARC_LUMPS[0] to 1 with features
# of ARC_LUMPS[1]; its top drawn from ARC_TOP_M[0] to [1] (Earth's range of site medians)
# with features of ARC_TOP_SCALE_M. The floor stops short of the drawn top where the
# weight is under 1; profiled alike on a drawn world of 6,000 km radius at 3.2M nodes over
# 21 sea seeds, the top comes to 0.7 / 1.7 / 2.5 km (p10 / p50 / p90), the crest 160 km
# behind the axis and the width 110 km (medians).
ARC_BEHIND_M = 110e3
ARC_BEHIND_SPREAD_M = 25e3
ARC_POSITION_M = 400e3
ARC_HALF_WIDTH_M = 55e3
ARC_LUMPS = (0.8, 120e3)
ARC_TOP_M = (400.0, 1900.0)
ARC_TOP_SCALE_M = 500e3
# The remnant arc stands 450 to 850 km behind the trench, its top 1.5 to 3.4 km deep
# (median about 2.5), its full width at half height 30 to 150 km (median about 60). Its
# crest lies REMNANT_PAST_BASIN_M past the back-arc basin's far edge (``back_arc_weight``),
# only beside a basin: faded out from REMNANT_BASIN_M[0] to [1] from the nearest node of a
# basin's core (weight over 0.5), and out where the nearest boundary changes (its distance
# behind that boundary jumps there: without the fade, on a drawn world of 6,000 km radius
# at 3.2M nodes, a remnant's end stood 3 km over a neighbour 6 km away, 664 m/km);
# REMNANT_HALF_WIDTH_M at half height; lumps from
# REMNANT_LUMPS[0] to 1 with features of REMNANT_LUMPS[1]; its top from REMNANT_TOP_M[0]
# to [1] with features of REMNANT_TOP_SCALE_M; faded in from land over REMNANT_FADE_M.
REMNANT_PAST_BASIN_M = 60e3
REMNANT_BASIN_M = (100e3, 250e3)
REMNANT_BEHIND_M = (300e3, 1000e3)
REMNANT_HALF_WIDTH_M = 30e3
REMNANT_LUMPS = (0.6, 100e3)
REMNANT_TOP_M = (1500.0, 3300.0)
REMNANT_TOP_SCALE_M = 400e3
REMNANT_FADE_M = (100e3, 200e3)
ARC_SHALLOWEST_M = 300.0
ARC_SEED_POSITION = 4101
ARC_SEED_LUMPS = 4102
ARC_SEED_TOP = 4103
ARC_SEED_REMNANT_TOP = 4104
ARC_SEED_REMNANT_LUMPS = 4105
LN2 = float(np.log(2.0))


def _between(z: F64, low: float, high: float, edge: float) -> F64:
    """From ``low`` to ``high`` as the unit-spread noise ``z`` runs from -edge to edge."""
    return low + (high - low) * smoothstep(z, -edge, edge)


def island_arcs(
    mesh: SphereMesh,
    water: B,
    depth: F64,
    coast_m: F64,
    plates: Tectonics,
    gate: F64,
    kept: F64,
    sea_seed: int,
) -> tuple[F64, F64, F64]:
    """The floor with frontal and remnant arcs, and their 0..1 weights.

    ``gate`` is the ocean-ocean trench's presence (``ocean_trench_gate``), not its
    strength: a frontal arc stands where its trench stands, and its height does not follow
    the trench's depth. The remnant arcs follow the back-arc basins. The lifts are scaled
    by ``kept``; land is untouched.
    """
    behind = -plates.across_m
    frontal = np.zeros(mesh.size)
    remnant = np.zeros(mesh.size)
    lifted = depth.copy()
    on = np.flatnonzero(water & (gate > 0))
    if len(on):
        pos = ARC_BEHIND_M + ARC_BEHIND_SPREAD_M * sphere_noise(
            mesh, on, ARC_POSITION_M, sea_seed + ARC_SEED_POSITION
        )
        lumps = _between(
            sphere_noise(mesh, on, ARC_LUMPS[1], sea_seed + ARC_SEED_LUMPS), ARC_LUMPS[0], 1, 1
        )
        top = _between(
            sphere_noise(mesh, on, ARC_TOP_SCALE_M, sea_seed + ARC_SEED_TOP), *ARC_TOP_M, 1.2
        )
        frontal[on] = gate[on] * lumps * np.exp(
            -LN2 * ((behind[on] - pos) / ARC_HALF_WIDTH_M) ** 2
        )
        goal = np.maximum(top, ARC_SHALLOWEST_M)
        lifted[on] -= kept[on] * frontal[on] * np.maximum(lifted[on] - goal, 0.0)
    basin, far = back_arc_weight(mesh, water, coast_m, plates, sea_seed)
    core = np.flatnonzero(basin > 0.5)
    near = np.flatnonzero(
        water & (behind > REMNANT_BEHIND_M[0]) & (behind < REMNANT_BEHIND_M[1])
        & (coast_m > REMNANT_FADE_M[0])
    )
    if len(core) and len(near):
        unit = mesh.xyz / np.linalg.norm(mesh.xyz, axis=1)[:, None]
        chord = 2 * np.sin(REMNANT_BASIN_M[1] / mesh.radius_m / 2)
        apart = KDTree(unit[core]).query(unit[near], distance_upper_bound=chord)[0]
        apart_m = 2 * mesh.radius_m * np.arcsin(np.clip(apart / 2, 0, 1))
        on = near[np.isfinite(apart)]
        apart_m = apart_m[np.isfinite(apart)]
        lumps = _between(
            sphere_noise(mesh, on, REMNANT_LUMPS[1], sea_seed + ARC_SEED_REMNANT_LUMPS),
            REMNANT_LUMPS[0], 1, 1,
        )
        top = _between(
            sphere_noise(mesh, on, REMNANT_TOP_SCALE_M, sea_seed + ARC_SEED_REMNANT_TOP),
            *REMNANT_TOP_M, 1.2,
        )
        crest = far[on] + REMNANT_PAST_BASIN_M
        remnant[on] = (
            plates.side[on]
            * (1 - smoothstep(apart_m, *REMNANT_BASIN_M))
            * lumps
            * np.exp(-LN2 * ((behind[on] - crest) / REMNANT_HALF_WIDTH_M) ** 2)
            * smoothstep(coast_m[on], *REMNANT_FADE_M)
        )
        goal = np.maximum(top, ARC_SHALLOWEST_M)
        lifted[on] -= kept[on] * remnant[on] * np.maximum(lifted[on] - goal, 0.0)
    return lifted, frontal, remnant
