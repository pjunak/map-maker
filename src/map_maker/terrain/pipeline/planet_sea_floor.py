# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""The planet's sea floor: display bathymetry from continental margins and plate age.

Shelf, slope, rise, trenches, fracture zones and abyssal hills of the ocean floor,
the plate-derived sea-floor age they follow and the delta shelves river sediment
builds. The trench term shares the land forcing's margin strike field and every
noise field here uses the forcing seed.
"""

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

from map_maker.terrain.pipeline.planet_forcing import MARGIN_GATE
from map_maker.terrain.pipeline.planet_kernels import multi_source_distance, multi_source_nearest
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import fbm3, value_noise3
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, plate_tectonics

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

TRENCH_DEPTH_M = 3500.0
# Past the shelf edge the sea floor falls towards SLOPE_FOOT_M over an e-folding
# length that varies along the coast: SLOPE_LENGTH_M times exp(SLOPE_LENGTH_SPREAD
# x three-octave noise), so a quarter of the margins are shorter than about 50 km
# (walls) and a quarter longer than 320 km (borderlands and marginal plateaus).
# From the foot a rise deepens to the plate-age floor over RISE_LENGTH_M. Fitted to
# ETOPO 2022 on 12 km cells by distance past the 200 m line, where Earth's median
# depth is 0.5 km within 25 km, 2.5 km at 50-75 km, 3.5 km at 100-150 km and
# 4.3 km at 300-500 km, and at 50-75 km a tenth of the floor is shallower than
# 0.6 km and a tenth deeper than 4.5 km. The shelf edge wanders with the shelf
# width, so lengths on the map are about two thirds of these.
SHELF_EDGE_M = 140.0
SLOPE_FOOT_M = 3500.0
SLOPE_LENGTH_M = 125e3
SLOPE_LENGTH_SPREAD = 5.3
SLOPE_LENGTH_RANGE_M = (15e3, 800e3)
RISE_LENGTH_M = 350e3
# Delta shelf radius R = DELTA_SHELF_COEFF * sqrt(Qs [m^3/yr]) in m, capped.
DELTA_SHELF_COEFF = 15.0
MAX_DELTA_SHELF_M = 350e3
# Rivers delivering less than this (m^3/yr) build no visible delta shelf.
MIN_DELTA_FLUX_M3_YR = 1e7
HALF_SPREADING_M_PER_MYR = 40e3
RIDGE_COAST_CLEARANCE_M = 80e3
# Mid-ocean ridge segments between transform faults (m) and their largest
# sideways offset (m); fracture-zone troughs are a few hundred metres deep.
TRANSFORM_SPACING_M = 300e3
TRANSFORM_OFFSET_M = 120e3
FRACTURE_TROUGH_M = 500.0
MAX_SEA_FLOOR_AGE_MYR = 200.0
PLATE_CORE_KM2 = 2e6

def _smoothstep(x: F64, a: float | F64, b: float | F64) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def ocean_floor(
    mesh: SphereMesh,
    coast_m: F64,
    water: B,
    seed: int,
    sediment: tuple[I64, F64] | None = None,
    plates: Tectonics | None = None,
) -> F64:
    """Display bathymetry (m, negative) from continental margins and plate age.

    Near land: a shelf whose width varies along the coast (about 10-260 km), a
    continental slope that is a wall on some coasts and a broad borderland on
    others, and a rise that deepens to the plate's own floor over hundreds of
    kilometres (see SLOPE_FOOT_M). Offshore the floor follows sea-floor age
    (Stein and Stein 1992, GDH1): mid-ocean ridges lie where the oceans of two
    continents meet (like the Mid-Atlantic Ridge), crust ages with distance from
    them at a half spreading rate, and depth grows from ~2.6 km at the ridge to
    ~5.6 km on old floor. Trenches follow the active margins whose coastal
    ranges the forcing raises.

    ``sediment`` (mouth nodes, sediment flux in m^3/yr) widens the shelf around
    big river mouths: the volume builds a prograding wedge (Amazon, Yellow Sea,
    Bay of Bengal) instead of vanishing.
    """
    p = mesh.xyz
    width = 10e3 + 250e3 * _smoothstep(fbm3(p, seed + 707, 4, 14.0), -0.3, 0.4) ** 1.5
    if sediment is not None and len(sediment[0]):
        width = np.maximum(width, delta_shelf_width(mesh, *sediment))
    shelf = 20 + (SHELF_EDGE_M - 20) * _smoothstep(coast_m, 0, width)
    past = np.maximum(coast_m - width, 0.0)
    reach = np.clip(
        SLOPE_LENGTH_M * np.exp(SLOPE_LENGTH_SPREAD * fbm3(p, seed + 808, 3, 9.0)),
        *SLOPE_LENGTH_RANGE_M,
    )
    slope = (SLOPE_FOOT_M - SHELF_EDGE_M) * (1 - np.exp(-past / reach))
    if plates is None:
        plates = plate_tectonics(mesh, ~water, coast_m, seed)
    spreading = plate_sea_floor_age_myr(mesh, water, coast_m, plates, seed)
    if spreading is None:
        age_myr, fracture = sea_floor_age_myr(mesh, ~water), np.zeros(mesh.size)
    else:
        age_myr, fracture = spreading
    # The ridge crest is a broad swell, not a cusp: smooth age over ~2 Myr.
    young = 2600 + 365 * np.sqrt(np.sqrt(age_myr**2 + 4.0) - 2.0)
    old = 5651 - 2473 * np.exp(-0.0278 * age_myr)
    abyss = np.where(age_myr < 20, young, old)
    # The slope stops at the plate's floor where that is shallower than its foot
    # (young crust off a rifted coast); elsewhere the rise carries on down to it.
    rise = np.maximum(abyss - SLOPE_FOOT_M, 0.0) * (1 - np.exp(-past / RISE_LENGTH_M))
    depth = np.minimum(shelf + slope, np.maximum(abyss, shelf)) + rise
    blend = _smoothstep(past, 90e3, 700e3)
    # Rough young crust (abyssal hills, ridge flanks) smooths as sediment drapes it.
    hills = fbm3(p, seed + 909, 5, 6.0)
    depth -= blend * (120 + 280 * np.exp(-age_myr / 30)) * hills
    depth += blend * FRACTURE_TROUGH_M * fracture
    gate = _smoothstep(plates.leading, *MARGIN_GATE)
    strike = _smoothstep(fbm3(p, seed + 232, 3, 6.0), -0.4, 0.4)
    active = _smoothstep(gate * (0.35 + 0.65 * strike), 0.45, 0.85)
    depth += TRENCH_DEPTH_M * active * np.exp(-(((coast_m - width - 110e3) / 45e3) ** 2))
    # Ocean-ocean convergence: a trench on the down-going side of the boundary
    # (Marianas, Tonga); the volcanic arc would be new land, so it is left out.
    closing = _smoothstep(plates.convergence, 0.01, 0.05) * _smoothstep(coast_m, 150e3, 400e3)
    # Trenches wander off the plate boundary, deepen and shallow along strike
    # and break into segments at fracture zones and subducting ridges. A trench
    # lies on one side, so it shallows out where the nearest boundary changes.
    offset = plates.across_m - 40e3 - 30e3 * fbm3(p, seed + 1401, 3, 12.0)
    segments = plates.side * _smoothstep(fbm3(p, seed + 1402, 3, 10.0), -0.35, 0.05)
    strength = 0.55 + 0.45 * _smoothstep(fbm3(p, seed + 1403, 3, 6.0), -0.4, 0.4)
    depth += (
        0.8 * TRENCH_DEPTH_M * closing * segments * strength * np.exp(-((offset / 50e3) ** 2))
    )
    return np.where(water, -depth, 0.0)


def plate_sea_floor_age_myr(
    mesh: SphereMesh, water: B, coast_m: F64, plates: Tectonics, seed: int = 0
) -> tuple[F64, F64] | None:
    """Sea-floor age and 0..1 fracture-zone troughs from the spreading boundaries.

    Mid-ocean ridges are the plate boundaries that open under the sea; crust
    ages with distance from them at half the mean opening rate (a single rate
    keeps the age field continuous where the nearest ridge segment changes). Where an
    opening boundary crosses a continent it is a rift, so rift valleys on land
    continue offshore as ridges (Red Sea into the Gulf of Aden).

    Real ridges are not smooth arcs: transform faults cut them into segments
    tens to hundreds of kilometres long and offset each sideways (the
    Mid-Atlantic Ridge steps every ~50-500 km; the Romanche offset is ~900 km).
    Each segment's axis shifts by its own offset, and the age step this makes
    travels with the plates as a fracture zone: a scarp and narrow trough
    perpendicular to the ridge across the whole ocean. Returns None when no
    boundary opens under the sea.
    """
    near = plates.boundary_m < 0.75 * mesh.spacing_m
    ridge = np.flatnonzero(
        water
        & near
        & (plates.convergence < -0.005)
        & (coast_m > RIDGE_COAST_CLEARANCE_M)
        & (plates.across_m >= 0)
    )
    if not len(ridge):
        return None
    distance, owner = multi_source_nearest(ridge, ridge, mesh.ptr, mesh.nbr, mesh.length_m)
    owner = np.maximum(owner, 0)
    # Sources lie on one plate of each pair; the other plate is the far side.
    near_plate, far_plate = plates.plate[owner], plates.across_plate[owner]
    side = np.where(plates.plate == near_plate, 1.0, -1.0)
    # Transform faults step the ridge at intervals set by the pair's relative
    # rotation: the angle from its pole along the ridge indexes the segments.
    # Crust keeps its segment as it moves away, so fracture zones leave the
    # ridge at right angles and cross the ocean.
    pole = plates.rotation[near_plate] - plates.rotation[np.maximum(far_plate, 0)]
    pole /= np.maximum(np.linalg.norm(pole, axis=1), 1e-30)[:, None]
    along = mesh.radius_m * np.arccos(
        np.clip(np.einsum("ij,ij->i", mesh.xyz[owner], pole), -1, 1)
    )
    pair = (near_plate * 64 + far_plate).astype(np.float64)
    zeros = np.zeros(mesh.size)
    # Segment lengths vary (~100-500 km) rather than repeating evenly.
    u = along / TRANSFORM_SPACING_M
    u = u + 0.45 * value_noise3(np.c_[0.37 * u, pair, zeros + 0.5], seed + 1702)
    segment = np.floor(u)
    offset = TRANSFORM_OFFSET_M * value_noise3(np.c_[segment, pair, zeros], seed + 1701)
    half_rate = max(0.5 * float(np.mean(-plates.convergence[ridge])), 0.01)  # m/yr
    age = np.minimum(np.abs(side * distance - offset) / half_rate / 1e6, MAX_SEA_FLOOR_AGE_MYR)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    cut = (segment[src] != segment[mesh.nbr]) & (pair[src] == pair[mesh.nbr])
    # Fracture zones are as prominent as the age contrast across them: big
    # offsets leave ocean-wide scarps and troughs, small ones fade out.
    jump = np.abs(offset[src[cut]] - offset[mesh.nbr[cut]]) / (2 * TRANSFORM_OFFSET_M)
    fracture = np.zeros(mesh.size)
    np.maximum.at(fracture, src[cut], _smoothstep(jump, 0.15, 0.6))
    return age, np.where(water, fracture, 0.0)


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
