# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""The planet's sea floor: display bathymetry from continental margins and plate age.

Shelf, slope, rise and trenches of the ocean floor, the plate-derived ridge frame and
sea-floor age it follows, and the delta shelves river sediment builds; this module
composes them with the sea-only features of ``planet_sea_features`` and the plate-frame
texture of ``planet_sea_fabric`` (fabric, fracture zones, axial relief, plains and
seamounts, ADR-0189); enclosed basins are then drawn shallow one by one
(``planet_sea_basins``), island arcs raised behind ocean trenches (``planet_sea_arcs``),
continental fragments laid on it (``planet_sea_fragments``) and hotspot tracks last
(``planet_sea_tracks``). The trench term shares the land
forcing's margin strike field; ages, segments and every margin noise field use the
forcing seed. The sea-only features
and the texture use the sea-floor stage seed (ADR-0186). Authored sea profiles shape the
floor of their areas (ADR-0182).
"""

import functools
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from map_maker.terrain.domain.sea_floor import SeaProfile
from map_maker.terrain.pipeline.planet_forcing import MARGIN_GATE
from map_maker.terrain.pipeline.planet_kernels import multi_source_distance, multi_source_nearest
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_sea_arcs import island_arcs
from map_maker.terrain.pipeline.planet_sea_areas import SeaAreas
from map_maker.terrain.pipeline.planet_sea_basins import shallow_basins
from map_maker.terrain.pipeline.planet_sea_fabric import (
    FABRIC_GAIN,
    FABRIC_PAST_M,
    RidgeFrame,
    fabric_amplitude,
    plate_frame_relief,
    ridge_frame,
)
from map_maker.terrain.pipeline.planet_sea_features import (
    BACK_ARC_TARGET_M,
    ENCLOSED_TARGET_M,
    back_arc_basins,
    enclosed_seas,
    lift_basins,
    long_wave,
    long_wave_field,
    ocean_plateaus,
    ocean_trench_gate,
)
from map_maker.terrain.pipeline.planet_sea_fragments import continental_fragments
from map_maker.terrain.pipeline.planet_sea_margins import (
    TRENCH_DEPTH_M,
    Trench,
    coastal_trench,
    continental_margins,
    land_part_area,
)
from map_maker.terrain.pipeline.planet_sea_tracks import hotspot_tracks
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, plate_tectonics

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

# Across the shelf the floor deepens from 20 m at the coast to SHELF_EDGE_M at the
# shelf width; past the shelf edge it falls towards SLOPE_FOOT_M as
# 1 - exp(-(distance / slope length) ** MARGIN_SHAPE), and from one slope length past
# the edge a rise deepens to the plate-age floor the same way over the rise length.
# MARGIN_SHAPE > 1 starts each gently and steepens it: Earth's passive and active
# median depth by distance past the shelf edge (ETOPO 2022 on 12 km cells) fits it at
# 1.37-1.44, where one exponential needs e-folds of 139 km near the edge and 44 km at
# 125 km. Widths and lengths come by margin type and land-part size from
# ``planet_sea_margins`` (ADR-0189, P2).
SHELF_EDGE_M = 140.0
SLOPE_FOOT_M = 3500.0
MARGIN_SHAPE = 1.4
# The coastal trench's inner wall (``trench_relief``): its fall at the axis (two of its
# lengths), and the trench weight from which it replaces the margin whole. That weight
# was set by measuring the recombined planet against Earth's active margins (ADR-0189, P2).
WALL_AT_AXIS = 1 - float(np.exp(-(2.0**MARGIN_SHAPE)))
WALL_FULL_WEIGHT = 0.25
# Depth for age of the plate floor (ADR-0186): RIDGE_DEPTH_M + SUBSIDENCE_M * sqrt(t)
# up to OLD_FLOOR_FROM_MYR, then approaching OLD_FLOOR_DEPTH_M at OLD_FLOOR_RATE per
# Myr, continuous at the join; t is the age smoothed over about 2 Myr at the crest.
# Fitted so that the composed floor's far-sea median by age, spread and provinces
# included, follows Earth's (Seton et al. 2020 ages with ETOPO 2022), on the plate
# frame's ages of a kept 3.2M-node planet ground: within 25 m from 0 to 70 Myr, within
# about 100 m in the older bands, where the provinces lift the median unevenly.
RIDGE_DEPTH_M = 2765.0
SUBSIDENCE_M = 298.0
OLD_FLOOR_DEPTH_M = 5537.0
OLD_FLOOR_RATE = 0.0301
OLD_FLOOR_FROM_MYR = 19.4
# Delta shelf radius R = DELTA_SHELF_COEFF * sqrt(Qs [m^3/yr]) in m, capped.
DELTA_SHELF_COEFF = 15.0
MAX_DELTA_SHELF_M = 350e3
# Rivers delivering less than this (m^3/yr) build no visible delta shelf.
MIN_DELTA_FLUX_M3_YR = 1e7
HALF_SPREADING_M_PER_MYR = 40e3
RIDGE_COAST_CLEARANCE_M = 80e3
PLATE_CORE_KM2 = 2e6
# Authored sea profiles (ADR-0182). Water is at least MIN_SEA_DEPTH_M deep. A floor
# target is met on the nodes an area alone governs at least TARGET_RAMP_M past the
# shelf edge, where its correction acts in full; the correction fades in over that
# distance. With fewer such nodes than MIN_MEASURE_NODES a broader fallback measure
# is used, and with fewer than MIN_FALLBACK_NODES the target is not applied at that
# mesh. A met target lies within SEA_TARGET_TOLERANCE_M of the measured median.
MIN_SEA_DEPTH_M = 20.0
TARGET_RAMP_M = 200e3
MIN_MEASURE_NODES = 20
MIN_FALLBACK_NODES = 5
SEA_TARGET_TOLERANCE_M = 1.0
UNRESOLVED = "not resolved at this mesh"

def _smoothstep(x: F64, a: float | F64, b: float | F64) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _shelf_depth(coast_m: F64, width: F64) -> F64:
    """Depth (m) of the shelf ``coast_m`` from the coast: 20 m there, SHELF_EDGE_M at
    its edge ``width`` out."""
    return 20 + (SHELF_EDGE_M - 20) * _smoothstep(coast_m, 0, width)


def margin_fall(distance_m: F64, length_m: F64 | float) -> F64:
    """Share (0..1) of a slope's or rise's fall reached ``distance_m`` past its start."""
    return 1 - np.exp(-((distance_m / length_m) ** MARGIN_SHAPE))


def margin_depth(
    past_m: F64, shelf: F64 | float, slope_m: F64, rise_m: F64, abyss: F64
) -> F64:
    """Depth (m) of a margin ``past_m`` past its shelf edge: the slope to SLOPE_FOOT_M,
    stopped at the plate's floor where that is shallower (young crust off a rifted
    coast), and from its foot the rise down to the plate's floor; ``shelf`` is the
    shelf's depth over it."""
    slope = (SLOPE_FOOT_M - SHELF_EDGE_M) * margin_fall(past_m, slope_m)
    rise = np.maximum(abyss - SLOPE_FOOT_M, 0.0) * margin_fall(
        np.maximum(past_m - slope_m, 0.0), rise_m
    )
    return np.minimum(shelf + slope, np.maximum(abyss, shelf)) + rise


def trench_relief(
    trench: Trench, past_m: F64, shelf: F64, slope_m: F64, rise_m: F64, abyss: F64,
    margin: F64,
) -> F64:
    """What the coastal trench adds to a margin (m; negative where its inner wall lies
    above the margin); ``margin`` is ``margin_depth`` of the same arguments, drawn once by
    the caller.

    Landward of the axis the margin becomes one wall of the margins' own shape from the
    shelf edge down to the margin's depth at the axis, half the axis's distance past the
    edge long: Earth's active margins fall so, with 56 km, half the 110 km from their
    shelf edge to the trench (ADR-0189). The wall replaces the margin in a share that
    rises with the trench's weight, all of it from WALL_FULL_WEIGHT on, so the short
    slopes of small land parts give way to it. The trench itself is a Gaussian of
    TRENCH_DEPTH_M x its weight about the axis (``Trench.depth_m``). Where the trench
    ends along the coast its weight falls to 0 and the margin returns without a step.
    """
    # The axis's distance past this layer's shelf edge, so the wall meets this layer's
    # margin at the axis in every layer (1 m only avoids dividing by 0).
    axis = np.maximum(past_m - np.minimum(trench.offset_m, 0.0), 1.0)
    bottom = margin_depth(axis, SHELF_EDGE_M, slope_m, rise_m, abyss)
    wall = shelf + (bottom - SHELF_EDGE_M) * margin_fall(past_m, axis / 2) / WALL_AT_AXIS
    inner = wall - margin
    share = _smoothstep(trench.weight, 0.0, WALL_FULL_WEIGHT)
    return np.where(trench.offset_m < 0, share * inner, 0.0) + trench.depth_m()


def _young_floor_m(age_myr: F64) -> F64:
    # The ridge crest is a broad swell, not a cusp: age is smoothed over ~2 Myr.
    return RIDGE_DEPTH_M + SUBSIDENCE_M * np.sqrt(np.sqrt(np.square(age_myr) + 4.0) - 2.0)


def plate_floor_depth_m(age_myr: F64) -> F64:
    """Depth (m) of the plate floor for its age (Myr), before spread and structure."""
    join = float(_young_floor_m(np.array([OLD_FLOOR_FROM_MYR]))[0])
    old = OLD_FLOOR_DEPTH_M - (OLD_FLOOR_DEPTH_M - join) * np.exp(
        -OLD_FLOOR_RATE * (age_myr - OLD_FLOOR_FROM_MYR)
    )
    return np.where(age_myr < OLD_FLOOR_FROM_MYR, _young_floor_m(age_myr), old)


def ocean_floor(
    mesh: SphereMesh,
    coast_m: F64,
    water: B,
    seed: int,
    sea_seed: int,
    sediment: tuple[I64, F64] | None = None,
    plates: Tectonics | None = None,
    seas: SeaAreas | None = None,
) -> F64:
    """Display bathymetry (m, negative) from continental margins and plate age.

    Near land: a shelf, a continental slope to SLOPE_FOOT_M and a rise that deepens
    to the plate's own floor, their lengths set by the margin type (wide passive
    margins, narrow active ones), varying along the coast and scaled down round small
    islands (``planet_sea_margins``). Offshore the floor follows sea-floor age:
    mid-ocean ridges lie where the oceans of two continents meet (like the
    Mid-Atlantic Ridge), crust ages with distance from them at a half spreading
    rate, and the floor's median deepens with age as Earth's does, from ~3.1 km at
    the ridge to ~5.0 km on old floor (``plate_floor_depth_m``). Ocean plateaus, seas
    behind narrow openings and back-arc basins rise from it (``planet_sea_features``).
    Trenches follow the active margins whose coastal ranges the forcing raises, on the
    side the land's plate moves to. The
    deep floor is drawn in the plates' frame (``planet_sea_fabric``): fabric along the
    flow, fracture zones, axial relief by spreading rate, plains on old passive floor
    and seamounts; a weak long wave scatters it about its depth for age. Hotspot tracks
    (``planet_sea_tracks``) are the last step that draws the floor: a load on the
    finished floor, so nothing is added on them and the floor they lift stays as deep
    as their cap. Authored seas' targets are met after them, on the floor that carries
    them.

    ``seed`` is the forcing stage seed (ages, segments, plates, margins, trenches) and
    ``sea_seed`` the sea-floor stage seed (the sea-only features and the texture).

    ``sediment`` (mouth nodes, sediment flux in m^3/yr) widens the shelf around
    big river mouths: the volume builds a prograding wedge (Amazon, Yellow Sea,
    Bay of Bengal) instead of vanishing.

    ``seas`` are authored sea profiles (see ``authored_ocean_floor``); without them,
    or when all are automatic, the floor is wholly procedural.
    """
    return authored_ocean_floor(
        mesh, coast_m, water, seed, sea_seed, sediment, plates, seas
    )[0]


@dataclass(frozen=True, slots=True)
class SeaTarget:
    """How one authored sea area's floor came out.

    ``measure`` is "normal" (the area's core at least TARGET_RAMP_M past the shelf
    edge), "fallback" (most of the area away from the coast, on coarse meshes),
    "not resolved at this mesh" (too few nodes; no target applied) or "no target".
    ``measured_m`` is the median depth (m below sea level) of the composed floor,
    before the volcanoes' edifices, on the measure's ``nodes``.
    """

    id: str
    name: str
    setting: str
    area_km2: float
    target_m: float | None
    measured_m: float | None
    measure: str
    nodes: int
    within_tolerance: bool | None


def authored_ocean_floor(
    mesh: SphereMesh,
    coast_m: F64,
    water: B,
    seed: int,
    sea_seed: int,
    sediment: tuple[I64, F64] | None = None,
    plates: Tectonics | None = None,
    seas: SeaAreas | None = None,
) -> tuple[F64, tuple[SeaTarget, ...]]:
    """``ocean_floor`` shaped by authored sea profiles, and how each area came out.

    Each profile acts on the procedural terms inside its area, blended across its
    edge (ADR-0182): an authored shelf width or slope length replaces the margin's
    own; the plate floor keeps the setting's share of its structure about the
    area's median; a target shallower than the shelf edge levels the area at it;
    relief sets the rms of the fabric; fracture zones and trenches take the setting's
    factors; the sea-only features, the long wave, the axial relief and the seamounts
    scale with the share of structure kept.
    One residual pass then moves each area's median to its target. Land is never
    touched, and water stays at least MIN_SEA_DEPTH_M deep. When every profile is
    automatic the floor is exactly the procedural one.
    """
    if seas is not None and all(profile.automatic for profile in seas.profiles):
        seas = None
    p = mesh.xyz
    if plates is None:
        plates = plate_tectonics(mesh, ~water, coast_m, seed)
    # The margin weight of the coastal ranges (planet_forcing): leading edges, varied
    # along strike.
    gate = _smoothstep(plates.leading, *MARGIN_GATE)
    strike = _smoothstep(fbm3(p, seed + 232, 3, 6.0), -0.4, 0.4)
    active = _smoothstep(gate * (0.35 + 0.65 * strike), 0.45, 0.85)
    part_m2 = land_part_area(mesh, ~water)
    margins = continental_margins(mesh, water, coast_m, active, seed, part_m2)
    delta = None
    if sediment is not None and len(sediment[0]):
        delta = delta_shelf_width(mesh, *sediment)

    def lengths(width: F64, reach: F64) -> tuple[F64, F64]:
        # The delta's shelf and the authored widths and lengths act on every layer.
        if delta is not None:
            width = np.maximum(width, delta)
        if seas is not None:
            width = seas.blend([_shelf_width(s, width, delta) for s in seas.profiles], width)
            reach = seas.blend(
                [reach if s.slope_length_km is None else s.slope_length_km * 1e3
                 for s in seas.profiles],
                reach,
            )
            # An authored width of 0 (no shelf) must not divide by zero below.
            width = np.maximum(width, 1.0)
        return width, reach

    # Per layer of margins (the nearest land's first, then the larger lands'): the distance
    # past its shelf edge, its shelf's depth, and its slope and rise lengths.
    layers: list[tuple[F64, F64, F64, F64]] = []
    for layer_shelf, layer_slope, layer_rise, layer_coast in margins.layers(coast_m):
        w, r = lengths(layer_shelf, layer_slope)
        layers.append(
            (np.maximum(layer_coast - w, 0.0), _shelf_depth(layer_coast, w), r, layer_rise)
        )
    # The coastal trench is placed from the nearest land's shelf.
    width = lengths(margins.shelf_m, margins.slope_m)[0]
    # The later stages read the margin that stands: the least distance past a shelf edge
    # and the shallowest shelf over the layers. Both are continuous, where the shallowest
    # layer's own would step where another layer becomes the shallowest.
    past = functools.reduce(np.minimum, [layer[0] for layer in layers])
    shelf = functools.reduce(np.minimum, [layer[1] for layer in layers])
    frame = plate_sea_floor_age_myr(mesh, water, coast_m, plates, seed)
    age_myr = sea_floor_age_myr(mesh, ~water) if frame is None else frame.age_myr
    abyss = plate_floor_depth_m(age_myr)
    measures: list[tuple[I64, str]] = []
    kept = np.ones(mesh.size)
    if seas is not None:
        measures = [
            _measurement_set(seas, area, past, coast_m, mesh.spacing_m)
            for area in range(len(seas.profiles))
        ]
        abyss = _keep_structure(seas, abyss, measures)
        kept = seas.blend([s.defaults.structure_kept for s in seas.profiles], kept)
    # Where the margins of larger lands reach, the shallowest floor stands (an island on a
    # continent's shelf sits on the shelf): each layer's margin with the trench's wall and
    # trough drawn on it, and the shallowest of them.
    coastal = coastal_trench(mesh, water, coast_m, plates, margins.kind, width, part_m2)
    depth = np.full(mesh.size, np.inf)
    floor = np.full(mesh.size, np.inf)
    for p_layer, s_layer, r, rise in layers:
        margin = margin_depth(p_layer, s_layer, r, rise, abyss)
        depth = np.minimum(depth, margin)
        floor = np.minimum(floor, margin + trench_relief(
            coastal, p_layer, s_layer, r, rise, abyss, margin
        ))
    del layers
    # What the trench adds to the shallowest margin (authored settings scale it).
    trench = floor - depth
    del floor
    # Ocean-ocean convergence: a trench on the down-going side of the boundary
    # (Marianas, Tonga), and behind it on the overriding side its island arc under water
    # (``island_arcs``, where the trench stands, whatever its depth; the volcanism stage
    # stands the islands). Trenches wander off the plate boundary, deepen and shallow
    # along strike and break into segments at fracture zones and subducting ridges. A
    # trench lies on one side, so it shallows out where the nearest boundary changes.
    arc_gate, trench_strength = ocean_trench_gate(mesh, plates, coast_m, seed)
    offset = plates.across_m - 40e3 - 30e3 * fbm3(p, seed + 1401, 3, 12.0)
    ocean_trench = (
        0.8 * TRENCH_DEPTH_M * (arc_gate * trench_strength) * np.exp(-((offset / 50e3) ** 2))
    )
    # The fabric's rms by spreading rate (Earth's band rms), faded in past the shelf edge.
    sigma = np.zeros(mesh.size) if frame is None else FABRIC_GAIN * fabric_amplitude(
        frame.rate_m_yr
    )
    fabric_gate = _smoothstep(past, *FABRIC_PAST_M)
    ones = np.ones(mesh.size)
    if seas is None:
        trenches = trench + ocean_trench
        depth = _sea_features(
            depth + trenches, mesh, water, frame, coast_m, plates, kept, sea_seed
        )
        depth = _deep_floor(
            depth, frame, mesh, water, age_myr, past, coast_m, trenches, sigma, fabric_gate,
            ones, kept, sea_seed,
        )
        depth = shallow_basins(mesh, water, coast_m, depth, sea_seed)
        depth, _, _ = island_arcs(mesh, water, depth, coast_m, plates, arc_gate, kept, sea_seed)
        depth, _, _ = continental_fragments(
            mesh, water, depth, frame, coast_m, margins.kind, part_m2, kept, sea_seed
        )
        depth, _, _ = hotspot_tracks(mesh, water, depth, frame, coast_m, plates, kept, sea_seed)
        return np.where(water, -np.maximum(depth, MIN_SEA_DEPTH_M), 0.0), ()
    depth = _level_shallow_floors(seas, depth, shelf)
    sigma = seas.blend(
        [sigma if s.hill_relief_m is None else s.hill_relief_m for s in seas.profiles], sigma
    )
    # Shelf seas keep their texture right up to the coast.
    fabric_gate = seas.blend(
        [1.0 if s.setting == "shelf-sea" else fabric_gate for s in seas.profiles], fabric_gate
    )
    fracture_factor = seas.blend([s.defaults.fracture_zones for s in seas.profiles], ones)
    trench_factor = seas.blend([s.defaults.trenches for s in seas.profiles], ones)
    trenches = (trench + ocean_trench) * trench_factor
    depth = _sea_features(depth + trenches, mesh, water, frame, coast_m, plates, kept, sea_seed)
    depth = _deep_floor(
        depth, frame, mesh, water, age_myr, past, coast_m, trenches, sigma, fabric_gate,
        fracture_factor, kept, sea_seed,
    )
    # Enclosed basins are drawn where no authored setting holds, then the island arcs and
    # the fragments. Tracks are the last step that draws the floor; the authored targets
    # are then met on the floor that carries them (the target pass moves authored areas
    # only).
    authored = seas.blend(
        [0.0 if s.setting == "automatic" else 1.0 for s in seas.profiles], np.zeros(mesh.size)
    )
    depth = shallow_basins(mesh, water, coast_m, depth, sea_seed, authored)
    depth, _, _ = island_arcs(mesh, water, depth, coast_m, plates, arc_gate, kept, sea_seed)
    depth, _, _ = continental_fragments(
        mesh, water, depth, frame, coast_m, margins.kind, part_m2, kept, sea_seed
    )
    depth, _, _ = hotspot_tracks(mesh, water, depth, frame, coast_m, plates, kept, sea_seed)
    depth = np.maximum(_meet_targets(seas, depth, past, measures), MIN_SEA_DEPTH_M)
    return np.where(water, -depth, 0.0), _report(seas, depth, measures)


def _sea_features(
    depth: F64,
    mesh: SphereMesh,
    water: B,
    frame: RidgeFrame | None,
    coast_m: F64,
    plates: Tectonics,
    kept: F64,
    sea_seed: int,
) -> F64:
    """The composed floor with ridge-born plateaus, seas behind narrow openings and
    back-arc basins, in this order. ``kept`` (1 outside authored sea areas) scales each.
    Hotspot tracks are not here: they are the floor's last step."""
    depth, _ = ocean_plateaus(mesh, water, depth, frame, coast_m, kept, sea_seed)
    enclosed, seas = enclosed_seas(mesh, water, coast_m)
    depth = lift_basins(depth, enclosed * kept, seas, ENCLOSED_TARGET_M, mesh.area_m2)
    back_arc, basins = back_arc_basins(mesh, water, coast_m, plates, sea_seed)
    return lift_basins(depth, back_arc * kept, basins, BACK_ARC_TARGET_M, mesh.area_m2)


def _deep_floor(
    depth: F64,
    frame: RidgeFrame | None,
    mesh: SphereMesh,
    water: B,
    age_myr: F64,
    past: F64,
    coast_m: F64,
    trenches: F64,
    sigma: F64,
    gate: F64,
    fracture_factor: F64,
    kept: F64,
    sea_seed: int,
) -> F64:
    """The floor with its plate-frame texture (none without a ridge frame), at least
    MIN_SEA_DEPTH_M deep, then the long wave faded in like the fabric and scaled by
    ``kept`` (ADR-0189)."""
    if frame is not None:
        depth = depth + plate_frame_relief(
            frame, mesh, water, past, coast_m, trenches, sigma, gate, fracture_factor, kept,
            sea_seed,
        )
    depth = np.maximum(depth, MIN_SEA_DEPTH_M)
    n = long_wave_field(mesh, water, sea_seed)
    return depth + long_wave(mesh, water, age_myr, past, gate * kept, n)


def _shelf_width(profile: SeaProfile, width: F64, delta: F64 | None) -> float | F64:
    """An area's shelf width (m): authored, widened by delta shelves unless 0, or procedural."""
    if profile.shelf_width_km is None:
        return width
    authored = profile.shelf_width_km * 1e3
    if authored == 0 or delta is None:
        return authored
    return np.maximum(authored, delta)


def _measurement_set(
    seas: SeaAreas, area: int, past: F64, coast_m: F64, spacing_m: float
) -> tuple[I64, str]:
    """Nodes on which an area's median is taken, and which measure they are.

    Normally the nodes the area alone governs at least TARGET_RAMP_M past the shelf
    edge (all of them for shelf seas). With fewer than MIN_MEASURE_NODES, the nodes
    where it has at least half the weight, farther than one spacing from the coast;
    with fewer than MIN_FALLBACK_NODES of those, the area is not resolved.
    """
    nodes, weight = seas.nodes[area], seas.weights[area]
    core = nodes[weight >= 1.0]
    if seas.profiles[area].setting != "shelf-sea":
        core = core[past[core] >= TARGET_RAMP_M]
    if len(core) >= MIN_MEASURE_NODES:
        return core, "normal"
    broad = nodes[(weight >= 0.5) & (coast_m[nodes] > spacing_m)]
    if len(broad) >= MIN_FALLBACK_NODES:
        return broad, "fallback"
    return broad, UNRESOLVED


def _keep_structure(seas: SeaAreas, abyss: F64, measures: list[tuple[I64, str]]) -> F64:
    """The plate floor keeping each area's share k of its structure about the area's median.

    ``A' = K A + sum(w_a (1 - k_a) median_a(A))`` with ``K = sum(w_a k_a)``; inside a
    single area that is ``median + k (A - median)``.
    """
    kept = [s.defaults.structure_kept for s in seas.profiles]
    if all(k == 1.0 for k in kept):
        return abyss
    level: list[float] = []
    for area, (k, (nodes, _)) in enumerate(zip(kept, measures, strict=True)):
        if k == 1.0:
            level.append(0.0)
            continue
        if not len(nodes):
            # Nothing to measure on: the median of what the area governs.
            nodes = np.flatnonzero(seas.region == area)
        level.append((1 - k) * float(np.median(abyss[nodes])) if len(nodes) else 0.0)
    zero = np.zeros(len(abyss))
    return seas.blend(kept, zero) * abyss + seas.blend(level, zero)


def _level_shallow_floors(seas: SeaAreas, depth: F64, shelf: F64) -> F64:
    """Areas whose target is shallower than the shelf edge are levelled at it.

    Inside such an area the floor is ``20 + (target - 20) s`` m, ``s`` the share of the
    standing shelf's fall (``shelf``, m) from 20 m to SHELF_EDGE_M; across its edge this
    blends with the composed floor by the area's weight.
    """
    targets = [s.target_m for s in seas.profiles]
    shallow = [t is not None and t < SHELF_EDGE_M for t in targets]
    if not any(shallow):
        return depth
    zero = np.zeros(len(depth))
    share = seas.blend([1.0 if flag else 0.0 for flag in shallow], zero)
    weighted = seas.blend(
        [t if flag and t is not None else 0.0 for t, flag in zip(targets, shallow, strict=True)],
        zero,
    )
    target = np.where(share > 0, weighted / np.maximum(share, 1e-12), SHELF_EDGE_M)
    fall = (shelf - 20) / (SHELF_EDGE_M - 20)
    level = MIN_SEA_DEPTH_M + (target - MIN_SEA_DEPTH_M) * fall
    return depth + share * (level - depth)


def _meet_targets(
    seas: SeaAreas, depth: F64, past: F64, measures: list[tuple[I64, str]]
) -> F64:
    """One residual pass: each area's median moves to its target.

    Adds ``(T_a - M_a) w_a m``, with ``m = smoothstep(past, 0, TARGET_RAMP_M)`` for the
    normal measure of a sea that is not a shelf sea and 1 otherwise. Every median is
    taken before any correction.
    """
    ramp = _smoothstep(past, 0, TARGET_RAMP_M)
    correction = np.zeros(len(depth))
    for area, (profile, (nodes, measure)) in enumerate(
        zip(seas.profiles, measures, strict=True)
    ):
        target = profile.target_m
        if target is None or measure == UNRESOLVED:
            continue
        weighted = seas.weight(area) * (target - float(np.median(depth[nodes])))
        if measure == "normal" and profile.setting != "shelf-sea":
            weighted *= ramp
        correction += weighted
    return depth + correction


def _report(
    seas: SeaAreas, depth: F64, measures: list[tuple[I64, str]]
) -> tuple[SeaTarget, ...]:
    """What each authored area asked for and what the composed floor gives."""
    rows: list[SeaTarget] = []
    for area, (profile, (nodes, measure)) in enumerate(zip(seas.profiles, measures, strict=True)):
        if profile.automatic:
            continue
        target = profile.target_m
        measured = None
        if target is None:
            measure, nodes = "no target", nodes[:0]
        elif measure != UNRESOLVED:
            measured = float(np.median(depth[nodes]))
        rows.append(SeaTarget(
            seas.ids[area], seas.names[area], profile.setting, seas.area_km2[area], target,
            measured, measure, len(nodes),
            None if measured is None or target is None
            else abs(measured - target) <= SEA_TARGET_TOLERANCE_M,
        ))
    return tuple(rows)


def plate_sea_floor_age_myr(
    mesh: SphereMesh, water: B, coast_m: F64, plates: Tectonics, seed: int = 0
) -> RidgeFrame | None:
    """The ridge frame of every node, with its sea-floor age, from the spreading
    boundaries (``seed`` is the forcing seed); None when no boundary opens under the sea.

    Mid-ocean ridges are the plate boundaries that open under the sea; crust
    ages with distance from them at half the mean opening rate (a single rate
    keeps the age field continuous where the nearest ridge segment changes). Where an
    opening boundary crosses a continent it is a rift, so rift valleys on land
    continue offshore as ridges (Red Sea into the Gulf of Aden).

    Each node belongs to the ridge pair of its nearest ridge node: its pole is the
    pair's relative rotation pole and its rate the full opening rate there. Transform
    faults cut the ridge into segments by the node's own colatitude about that pole,
    so fracture zones follow flow lines, small circles about the pole, across the
    whole ocean (``ridge_frame``).
    """
    near = plates.boundary_m < 0.75 * mesh.spacing_m
    ridge = np.flatnonzero(
        water
        & near
        & (plates.convergence < -0.005)
        & (coast_m > RIDGE_COAST_CLEARANCE_M)
        & (plates.plate < plates.across_plate)
    )
    if not len(ridge):
        return None
    distance, owner = multi_source_nearest(ridge, ridge, mesh.ptr, mesh.nbr, mesh.length_m)
    owner = np.maximum(owner, 0)
    # Sources lie on one plate of each pair, chosen by the plates' identity (the sign of
    # ``across_m`` is no choice: it is -0.0 on one side's boundary nodes); the other plate
    # is the far side, so both flanks share the pair's id, pole and segments.
    near_plate, far_plate = plates.plate[owner], plates.across_plate[owner]
    side = np.where(plates.plate == near_plate, 1.0, -1.0)
    omega = plates.rotation[near_plate] - plates.rotation[np.maximum(far_plate, 0)]
    pole = omega / np.maximum(np.linalg.norm(omega, axis=1), 1e-30)[:, None]
    pair = (near_plate * 64 + far_plate).astype(np.float64)
    # The local full opening rate at the owning ridge node: |omega_rel x r|.
    at = mesh.xyz[owner] / np.linalg.norm(mesh.xyz[owner], axis=1)[:, None]
    rate = mesh.radius_m * np.linalg.norm(np.cross(omega, at), axis=1)
    half_rate = max(0.5 * float(np.mean(-plates.convergence[ridge])), 0.01)  # m/yr
    return ridge_frame(
        mesh.xyz, mesh.radius_m, pole, pair, side * distance, rate, half_rate, seed
    )


def delta_shelf_width(mesh: SphereMesh, mouths: I64, flux_m3_yr: F64) -> F64:
    """Shelf width (m) built by the sediment of the nearest big river mouth.

    Most sediment ever delivered leaves the shelf for deep-sea fans or is carried
    along the coast, so the shelf a river builds follows its present flux. With
    R = DELTA_SHELF_COEFF * sqrt(Qs), the Amazon (~4e8 m^3/yr) reaches ~300 km and
    the Rhone (~2e6 m^3/yr) ~20 km. It tapers around the mouth.
    """
    radius = np.minimum(
        DELTA_SHELF_COEFF * np.sqrt(np.maximum(flux_m3_yr, 0.0)), MAX_DELTA_SHELF_M
    )
    distance, owner = multi_source_nearest(
        mouths, np.arange(len(mouths), dtype=np.int64), mesh.ptr, mesh.nbr, mesh.length_m
    )
    reach = radius[np.maximum(owner, 0)]
    return np.where(owner >= 0, reach * (1 - _smoothstep(distance, 0.4 * reach, 1.4 * reach)), 0.0)


def sea_floor_age_myr(mesh: SphereMesh, land: B) -> F64:
    """Approximate sea-floor age: distance from the nearest ridge / half spreading rate.

    Ridges are placed on the boundaries between the oceans nearest to each large
    landmass (continents >= PLATE_CORE_KM2). With a single continent there are no
    ridges and all floor is old.
    """
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    keep = land[src] & land[mesh.nbr]
    graph = coo_matrix(
        (np.ones(int(keep.sum())), (src[keep], mesh.nbr[keep])), shape=(mesh.size, mesh.size)
    )
    _, component = connected_components(graph, directed=False)
    area = np.bincount(component[land], mesh.area_m2[land], int(component.max()) + 1)
    core = land & (area[component] >= PLATE_CORE_KM2 * 1e6)
    seeds = np.flatnonzero(core)
    if len(np.unique(component[seeds])) < 2:
        return np.full(mesh.size, 200.0)
    # A noisy metric bends and segments the ridge axes; equidistance lines on a
    # plain metric are smooth arcs unlike Earth's offset, zig-zag ridges.
    middle = 0.5 * (mesh.xyz[src] + mesh.xyz[mesh.nbr])
    warped = mesh.length_m * np.exp(0.6 * fbm3(middle, 4242, 4, 6.0))
    _, owner = multi_source_nearest(
        seeds, component[seeds].astype(np.int64), mesh.ptr, mesh.nbr, warped
    )
    boundary = ~land[src] & ~land[mesh.nbr] & (owner[src] != owner[mesh.nbr])
    ridge = np.unique(src[boundary])
    distance = multi_source_distance(
        ridge, np.zeros(ridge.size), mesh.ptr, mesh.nbr, mesh.length_m
    )
    return distance / HALF_SPREADING_M_PER_MYR
