# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""World inputs on the sphere mesh and their conversion to erosion forcing.

* Land is the exact vector point-in-polygon of prepared world land at each node.
* Coast distance is graph distance from land/water edge midpoints.
* Without geology a procedural forcing places ridged orogenic belts, active
  margins and weak inland craton uplift.
* With a geology recipe each resolved region gets a setting erodibility and a
  soft elevation target, from its landform or a setting default. Calibration
  later rescales its uplift towards that target.
"""

from dataclasses import dataclass
from math import exp

import numpy as np
import shapely
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree
from shapely.geometry import Polygon
from shapely.ops import unary_union

from map_maker.terrain.domain.landforms import LandformSettings
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import GeologyProfile, WorldGeologyRecipe
from map_maker.terrain.pipeline.planet_kernels import (
    accumulate,
    graded_flood,
    multi_source_distance,
    multi_source_nearest,
    priority_breach,
    steepest_receivers,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, smooth_over_land
from map_maker.terrain.pipeline.planet_noise import fbm3, value_noise3
from map_maker.terrain.pipeline.planet_tectonics import (
    Tectonics,
    fossil_sutures,
    plate_tectonics,
    plume_track,
)
from map_maker.terrain.pipeline.world import WorldMap
from map_maker.terrain.pipeline.world_geology import resolve_geology

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

# Setting -> (landform character, base elevation m, relief m, transition km) when
# a profile has no explicit landform. Unspecified settings stay procedural.
SETTING_INTENT: dict[str, tuple[str, float, float, float]] = {
    "active-belt": ("mountains", 900.0, 3200.0, 120.0),
    "volcanic": ("mountains", 700.0, 1800.0, 80.0),
    "stable-interior": ("plain", 380.0, 180.0, 150.0),
    "rift": ("hills", 250.0, 500.0, 60.0),
    "sedimentary-basin": ("plain", 120.0, 60.0, 120.0),
}
SETTING_ERODIBILITY = {
    "active-belt": 1.0,
    "volcanic": 0.8,
    "stable-interior": 0.5,
    "rift": 1.4,
    "sedimentary-basin": 2.5,
    "unspecified": 1.0,
}
OROGEN_DECAY_MYR = 120.0
OLD_CRUST_MA = 1000.0
OLD_CRUST_ERODIBILITY = 0.7
PLATEAU_PULSE_FRACTION = 0.2
UPLIFT_TEXTURE = 0.6
# Procedural uplift rates (m/yr) where no geology recipe applies. Active belts
# reach steady state. Shields rise as slowly as the slowest tenth of Earth's basins
# erode (under 10 m/Myr by 10Be) and swells as dynamic topography does; they erode
# so slowly (see SHIELD_ERODIBILITY) that their height is mostly inherited relief
# and accumulated uplift. Shield and swell rates and the inherited relief are tuned
# to Earth's hypsometry without its ice sheets and to its share of nearly flat land
# at each height, both measured on the planet's own mesh.
BELT_UPLIFT = 2.2e-3
PLATEAU_UPLIFT = 3e-4
MINOR_UPLIFT = 1e-3
HILL_UPLIFT = 8e-5
MARGIN_UPLIFT = 1e-3
CRATON_UPLIFT = 1.1e-5
SWELL_UPLIFT = 3.4e-5
# Swells rise mostly late, in the final PLATEAU_PULSE_FRACTION of the run, so their
# surfaces are old and little dissected while rivers cut in from their edges: risen
# steadily, they eroded to the same hills everywhere, and the uplands of Aethelara had
# a sixth of Earth's nearly flat ground. Plateaus behind great ranges keep rising
# steadily: raised late at their full rate, a plateau on hard flood basalt gained
# 7.6 km in 6 Myr that erosion never took back, and stood 9.2 km high.
SLOW_PULSE_SHARE = 0.8
# Erodibility outside active belts. Shields and plateaus erode so slowly that
# uplift outpaces them: they stay smooth and high while rivers cut in from their
# edges (the African plateau, the Colorado Plateau), instead of dissecting into
# badlands at continental scale.
SHIELD_ERODIBILITY = 0.25
# Fold-and-thrust belts (fold_train): anticlines about FOLD_WAVELENGTH_M apart,
# varying by FOLD_SPREAD, stepping sideways by up to FOLD_STEP wavelengths between
# en echelon segments, each plunging out along strike over segments of about
# 200 km (FOLD_SEGMENT_FREQUENCY, cycles per planet radius).
FOLD_WAVELENGTH_M = 45e3
FOLD_SPREAD = 0.25
FOLD_STEP = 0.5
FOLD_SEGMENT_FREQUENCY = 30.0
FOLD_FLOOR = 0.3  # share of an anticline's height left where it plunges out
FOLD_GAIN = 1.49  # 1 / mean plunge envelope (measured): belts keep their uplift
FOLD_MEAN = 0.375  # mean of a fold train across a belt, as of even cos^2 folds
FORELAND_DEPTH_M = 1500.0
INTERMONTANE_DEPTH_M = 800.0
# Between swells, old platforms sag into broad basins (Congo, Chad, Eyre, West
# Siberia, the Great Plains): on CRUST1.0 38 % of Earth's land without its ice sheets
# lies on more than 1 km of sediment, mostly in basins over 0.5 million km², and holds
# half of its nearly flat land on 12 km cells. Platform basins lie where the swell
# field is lowest on each world's land (full in its lowest PLATFORM_FULL share, none
# above its lowest PLATFORM_EDGE share, so every seed gets as many) and fill like
# flexural basins; ranges rising faster than PLATFORM_BOUND_UPLIFT (m/yr), margins,
# plateaus and flood basalts bound them, and hill country gives way to them.
PLATFORM_DEPTH_M = 800.0
PLATFORM_FULL = 0.21
PLATFORM_EDGE = 0.34
PLATFORM_BOUND_UPLIFT = (2e-5, 1e-4)
ALLUVIAL_RELIEF = 0.04
# Sediment plains are graded to carry their rivers' load to where they drain, and
# rise inland as Earth's do: its nearly flat land on more than 1 km of sediment
# stands a median 100 / 205 m at 100-300 / 300-700 km from the coast, rising about
# 0.26 m per km, where plains graded at 1e-4 (the Ganges plain's fall) stood 52 /
# 88 m. A plain filled level gave finer levels no way to tell where a river
# crossing it runs. Ground drained by small streams falls more steeply than big
# rivers do, so a plain carries shallow valleys between low interfluves: on Earth's
# plains on thick sediment, 12 km cells draining only themselves fall a median
# 0.0016, those draining 4-10 cells 0.0006 and big rivers 0.0003, and half the
# cells are nearly flat, in dry plains as in wet. Each plain node is graded at
# PLAIN_HEAD_SLOPE times (drainage area / PLAIN_HEAD_AREA_M2)^-PLAIN_SLOPE_EXPONENT,
# no less than PLAIN_SLOPE; graded alike everywhere, 90 % of Aethelara's plain cells
# were flat. Plains differ in how deeply their streams cut, about fourfold between
# quartiles at a given drainage area on Earth: the head grade varies smoothly from
# plain to plain by a log-normal factor of spread PLAIN_SPREAD; graded by area
# alone, only 5 % of the cells draining no neighbour were flat (Earth 32 %).
PLAIN_SLOPE = 2.7e-4
PLAIN_HEAD_SLOPE = 1.1e-3
PLAIN_HEAD_AREA_M2 = 150e6
PLAIN_SLOPE_EXPONENT = 0.6
PLAIN_SPREAD = 0.8
PLAIN_SPREAD_FREQUENCY = 8.0
# Rivers build delta plains where they reach the sea. On Earth's 12 km cells the land
# below 25 m nearest a river mouth (HydroRIVERS) grows about as its drainage area^0.46:
# a median 281 km² for rivers draining 1,000-10,000 km² and 2,400 km² for those
# draining 100,000-1,000,000 km², two to five times Aethelara's, whose land rose
# straight from its mouths. Ground below DELTA_MAX_HEIGHT_M within DELTA_RADIUS_M times
# (A / DELTA_REF_AREA_M2)^DELTA_RADIUS_EXPONENT of a mouth draining at least
# DELTA_MIN_AREA_M2 sinks and fills to a plain graded from the sea at PLAIN_SLOPE, as
# flat as Earth's delta plains.
DELTA_RADIUS_M = 20e3
DELTA_REF_AREA_M2 = 3e9
DELTA_RADIUS_EXPONENT = 0.23
DELTA_MAX_RADIUS_M = 80e3
DELTA_MAX_HEIGHT_M = 100.0
DELTA_MIN_AREA_M2 = 1e9
# How much of the land minor ranges, hill country and active margins cover: the
# ranges of their noise fields that open each kind, fitted with the uplift rates
# to Earth's land with 500 m or more of relief within 50 km (22.5 % on 48 km cells)
# and its smooth land at 200-1,000 m. Spread wider, every continent was crossed
# by ranges and hills, and a third of the land was rough.
MINOR_GATE = (0.15, 0.55)
HILL_GATE = (0.0, 0.5)
MARGIN_GATE = (0.35, 0.8)
# Below a range, a plain is built of alluvial fans that fall away from the foot of
# its slopes: on Copernicus GLO-90 below the Zagros at Kerman, the northern
# Apennines and the Himalaya, lowland 5-10 / 10-20 / 20-40 km out falls a median
# 4.1 / 2.4 / 1.9 m per km, about FAN_SLOPE at FAN_SCALE_M and as
# distance^-FAN_EXPONENT, reaching the plain's own grade some FAN_REACH_M out.
FAN_SLOPE = 0.0104
FAN_SCALE_M = 2500.0
FAN_EXPONENT = 0.7
FAN_REACH_M = 60e3
# A fan stands at most this share of its range's height above the plain.
FAN_RELIEF_SHARE = 0.3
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
RIFT_DEPTH_M = 900.0
# A rift's flanks are broad. Across six of Earth's rifts (Kenya, Ethiopia,
# Tanganyika, Rhine, Baikal, Rio Grande) on 12 km cells, the higher flank stands
# 440-480 m above the floor 50-70 km from the axis and still 220 m at 144 km, and
# the lower flank 190 m. Flanks rise at RIFT_FLANK_UPLIFT (m/yr) at the border
# faults, RIFT_LOW_FLANK of that on the side away from the master fault, and
# fall away over RIFT_FLANK_M. The floor lies RIFT_STEP of its half-width
# towards the master fault.
RIFT_FLANK_UPLIFT = 4e-4
RIFT_FLANK_M = 70e3
RIFT_LOW_FLANK = 0.5
RIFT_STEP = 0.8
# Delta shelf radius R = DELTA_SHELF_COEFF * sqrt(Qs [m^3/yr]) in m, capped.
DELTA_SHELF_COEFF = 15.0
MAX_DELTA_SHELF_M = 350e3
# Rivers delivering less than this (m^3/yr) build no visible delta shelf.
MIN_DELTA_FLUX_M3_YR = 1e7
# Old orogens are worn low and broad. On 12 km cells Earth's (Urals, Appalachians,
# Scandes, Great Dividing Range) stand 0.4-0.7 km above the land 150-300 km to
# either side and are 85-130 km wide at half that height. Rising at this share
# of an active belt's rate over these half-widths (m), the planet's do too; at
# 0.45 and 40-100 km they stood 1.7-1.9 km high and 60 km wide, as young ranges do.
OLD_OROGEN_SHARE = 0.02
OLD_HALF_WIDTH_M = (100e3, 250e3)
# Old orogens stand on the sutures of OLD_PLATE_COUNT older plates and minor belts
# on those of TERRANE_COUNT small terranes, where these closed at a rate (m/yr)
# within the gate. Sutures run as open arcs about 2,400 and 600 km long between
# junctions (Urals 2,500 km, Appalachians 2,400 km; Jura 300 km, Brooks Range
# 1,000 km).
OLD_PLATE_COUNT = 30
OLD_SUTURE_GATE = (0.02, 0.045)
TERRANE_COUNT = 450
TERRANE_GATE = (-0.005, 0.01)
# Along-strike height of a belt between saddles (this share) and massifs (1). The
# lowest tenth of the crest of Earth's young ranges (Alps, Pyrenees, Caucasus,
# Zagros, Tian Shan, Himalaya) stands 0.44-0.75 of the median above the land
# beside them.
MASSIF_FLOOR = 0.3
# Flood basalts are hard rock that neither rises nor stands high on its own: on shields
# Earth's traps stand 0.4-0.9 km (Deccan, Siberian, Parana, Columbia River), higher
# only on other uplift (the Ethiopian and Emeishan traps). Ranges rising faster than
# these rates (m/yr: 30 to 100 m/Myr) exhume a lava pile 1-2 km thick within a 30 Myr
# run; the rock beneath then sets erodibility.
TRAP_STRIP_UPLIFT = (3e-5, 1e-4)
TRAP_ERODIBILITY = 0.35
TRAP_RADIUS_M = 450e3
TRAP_AGE_MYR = 65.0
HALF_SPREADING_M_PER_MYR = 40e3
RIDGE_COAST_CLEARANCE_M = 80e3
# Mid-ocean ridge segments between transform faults (m) and their largest
# sideways offset (m); fracture-zone troughs are a few hundred metres deep.
TRANSFORM_SPACING_M = 300e3
TRANSFORM_OFFSET_M = 120e3
FRACTURE_TROUGH_M = 500.0
MAX_SEA_FLOOR_AGE_MYR = 200.0
PLATE_CORE_KM2 = 2e6
REFERENCE_RELIEF_M_PER_MM_YR = 5000.0


def node_source_xy(frame: WorldFrame, mesh: SphereMesh) -> tuple[F64, F64]:
    """Node positions in the world SVG frame (respecting the central meridian)."""
    return source_xy(frame, mesh.xyz)


def source_xy(frame: WorldFrame, xyz: F64) -> tuple[F64, F64]:
    """Unit vectors to world SVG frame coordinates (respecting the central meridian)."""
    lon = np.rad2deg(np.arctan2(xyz[:, 1], xyz[:, 0]))
    lat = np.rad2deg(np.arcsin(np.clip(xyz[:, 2], -1, 1)))
    offset = (lon - frame.central_meridian_deg + 180) % 360
    return (
        frame.bounds[0] + offset / 360 * frame.width,
        frame.bounds[1] + (90 - lat) / 180 * frame.height,
    )


def land_on_mesh(world: WorldMap, mesh: SphereMesh) -> B:
    land = unary_union(
        [Polygon(c.exterior, c.holes) for view in world.land for c in view.components]
    )
    shapely.prepare(land)
    x, y = node_source_xy(world.project.frame, mesh)
    return np.asarray(shapely.contains_xy(land, x, y), dtype=bool)


def coast_distance(mesh: SphereMesh, land: B) -> F64:
    """Graph distance (m) from every node to the nearest land/water edge midpoint."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    crossing = land[src] != land[mesh.nbr]
    if not np.any(crossing):
        return np.full(mesh.size, np.inf)
    return multi_source_distance(
        src[crossing], mesh.length_m[crossing] / 2, mesh.ptr, mesh.nbr, mesh.length_m
    )


def _smoothstep(x: F64, a: float | F64, b: float | F64) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cratonic_profile(coast_m: F64) -> F64:
    """Relative stable-continent uplift: marginal swell and a broad interior sag.

    Passive margins flex up into an escarpment 30-200 km inland (Wang and Willett
    2021) while old interiors subside into broad basins. Interior drainage
    therefore gathers into a few trunk rivers that breach the rim, instead of
    radiating from a central dome.
    """
    swell = np.exp(-(((coast_m - 150e3) / 150e3) ** 2))
    sag = _smoothstep(coast_m, 500e3, 1500e3)
    return np.maximum(0.15, 0.55 + 0.9 * swell - 0.35 * sag)


def ridge_profile(distance_m: F64, half_width_m: F64) -> F64:
    """Uplift across a range: a broad axial zone falling to a defined front."""
    return 1 - _smoothstep(distance_m, 0.25 * half_width_m, half_width_m)


# Composite orogen across strike, in units of the main range's half-width:
# (offset, half-width, relative uplift, segment-gate seed offset). Real belts are
# several parallel ranges (Himalaya: Siwalik foothills, Lesser and Greater
# Himalaya, Tethyan ranges; Andes: Cordilleras Occidental and Oriental) with
# longitudinal valleys between them that carry rivers along strike.
OROGEN_RANGES = (
    (0.0, 1.0, 1.0, 0),  # main axis
    (1.35, 0.4, 0.55, 1),  # frontal range
    (2.1, 0.3, 0.25, 2),  # foothills
    (-1.7, 0.55, 0.7, 3),  # hinterland range
)


def strike_variation(
    p: F64, seed: int, across_m: F64, half_width_m: F64, side: F64
) -> tuple[F64, F64, F64]:
    """Along-strike variety of a mountain belt: (bent across distance, half-width, height).

    A single cross-section swept along a 3,000-5,000 km plate boundary erodes
    into an evenly high wall with rail-like parallel valleys. Real belts vary
    along strike:
    * the crest bends and wanders (~400 km) and steps sideways between en
      echelon segments (Zagros, Tien Shan, the Andean oroclines);
    * width changes two- to threefold (Andes ~200 km, ~700 km at the Altiplano);
    * height rises into massifs and falls to saddles and passes every few
      hundred kilometres (Alps: Mont Blanc and Monte Rosa massifs, the Brenner).

    The bend and the steps go to one side of the boundary, so they fade with
    ``side`` (``Tectonics.side``) where the nearest boundary changes.
    """
    bend = 0.8 * half_width_m * fbm3(p, seed + 1501, 3, 14.0)
    step = 0.9 * half_width_m * np.tanh(3.0 * fbm3(p, seed + 1502, 2, 7.0))
    half = half_width_m * (0.6 + 0.8 * _smoothstep(fbm3(p, seed + 1503, 3, 6.0), -0.4, 0.4))
    relief = fbm3(p, seed + 1504, 3, 9.0) + 0.5 * fbm3(p, seed + 1505, 2, 22.0)
    massif = MASSIF_FLOOR + (1 - MASSIF_FLOOR) * _smoothstep(relief, -0.35, 0.35)
    # Belts end and restart: gaps of low ground between segments.
    gaps = _smoothstep(fbm3(p, seed + 1506, 3, 4.0), -0.45, -0.1)
    return across_m - side * (bend + step), half, massif * gaps


def orogen_profile(across_m: F64, half_width_m: F64, p: F64, seed: int, side: F64) -> F64:
    """Parallel, en-echelon ranges of one orogen from the signed across-strike distance.

    The ranges beside the main axis stand on one side each and fade with ``side``.
    """
    uplift = np.zeros_like(across_m)
    # Mountain fronts are ragged: spurs reach out and embayments cut in every
    # ~100-200 km, so no range has a ruler-straight edge.
    ragged = 1 + 0.35 * fbm3(p, seed + 1601, 3, 30.0)
    for offset, half, weight, gate_seed in OROGEN_RANGES:
        if gate_seed:
            # Subsidiary ranges wander, change height and appear only in some
            # stretches (en echelon segments) instead of running alongside like rails.
            wander = 1 + 0.5 * fbm3(p, seed + 1200 + gate_seed, 3, 9.0)
            strength = (0.5 + 0.5 * fbm3(p, seed + 1300 + gate_seed, 3, 6.0)) * side
            gate = _smoothstep(fbm3(p, seed + 1100 + gate_seed, 3, 10.0), 0.0, 0.35)
        else:
            wander, strength, gate = np.ones_like(across_m), 1.0, 1.0
        centre = offset * half_width_m * wander
        profile = ridge_profile(np.abs(across_m - centre), half * half_width_m * ragged)
        uplift = np.maximum(uplift, weight * strength * gate * profile)
    return uplift


def fold_train(p: F64, across_m: F64, seed: int, spacing_m: float) -> F64:
    """Uplift share (mean FOLD_MEAN) of the anticlines in a fold-and-thrust belt.

    Folds run parallel to the belt about ``across_m`` from its axis, but not as
    rails: their spacing varies, they step sideways between en echelon
    segments, and each anticline rises into culminations and plunges out
    along strike over its own stretch of noise, as in the Zagros or the
    Valley and Ridge. Each crest index samples noise at its own offset, so
    neighbouring folds end in different places; the jump between indices lies
    in the synclines, where the fold is low. Where the mesh cannot resolve the
    wavelength, the train fades to its mean instead of aliasing into noise.
    """
    wavelength = FOLD_WAVELENGTH_M * (1 + FOLD_SPREAD * fbm3(p, seed + 263, 2, 20.0))
    phase = across_m / wavelength + FOLD_STEP * np.tanh(2.5 * fbm3(p, seed + 264, 2, 40.0))
    crest = (0.5 + 0.5 * np.cos(2 * np.pi * phase)) ** 2
    shifted = p + np.round(phase)[:, None] * np.array([0.61, -0.37, 0.43])
    plunge = _smoothstep(fbm3(shifted, seed + 265, 3, FOLD_SEGMENT_FREQUENCY), -0.3, 0.25)
    folds = FOLD_GAIN * crest * (FOLD_FLOOR + (1 - FOLD_FLOOR) * plunge)
    resolved = _smoothstep(wavelength / spacing_m, 2.2, 3.2)
    return FOLD_MEAN + resolved * (folds - FOLD_MEAN)


def flood_basalts(mesh: SphereMesh, land: B, coast_m: F64, plates: Tectonics) -> F64:
    """0..1 cover of flood-basalt plateaus where old plume heads reached land.

    A plume's first arrival erupts a large igneous province (Deccan 0.5 M km^2,
    Siberian Traps, Parana, Columbia River) at the far, old end of its hotspot
    track. Stacked resistant lava flows erode slowly into flat-topped plateaus
    with stepped escarpments.
    """
    cover = np.zeros(mesh.size)
    for index in range(len(plates.plumes)):
        speed = float(plates.plume_speed_m_yr[index])
        if speed < 1e-4:
            continue
        distance = min(TRAP_AGE_MYR * 1e6 * speed, 4000e3)
        head = plume_track(plates, index, np.array([distance]), mesh.radius_m)[0]
        node = int(np.argmax(mesh.xyz @ head))
        if not land[node] or coast_m[node] < 200e3:
            continue
        reach = np.arccos(np.clip(mesh.xyz @ head, -1, 1)) * mesh.radius_m
        lobes = TRAP_RADIUS_M * (1 + 0.35 * fbm3(mesh.xyz, 7000 + index, 3, 6.0))
        cover = np.maximum(cover, 1 - _smoothstep(reach, 0.6 * lobes, lobes))
    return np.where(land, cover, 0.0)


def strike_lithology(
    across_m: F64, half_width_m: F64, orogen: F64, phase: F64, side: F64
) -> F64:
    """Erodibility multiplier of rock bands parallel to an orogen's strike.

    A hard crystalline core with alternating weak and strong bands outward:
    rivers find the weak bands and run along strike before breaking through,
    and divides pin on the hard rock (Bernard et al. 2021).
    """
    core = 1 - 0.45 * (1 - _smoothstep(np.abs(across_m), 0.3 * half_width_m, 0.7 * half_width_m))
    bands = 1 + 0.12 * side * np.cos(2 * np.pi * across_m / (0.9 * half_width_m) + phase)
    return 1 + orogen * (core * bands - 1)


def rift_profile(across_m: F64, half_m: F64, polarity: F64) -> tuple[F64, F64, F64]:
    """A rift across strike: (distance from the valley's axis, floor 0..1, flank uplift 0..1).

    Rifts are chains of half-grabens ~100-200 km long whose master fault switches
    side at each accommodation zone (``polarity`` +1 or -1: the side it is on).
    The floor lies against the master fault, so the valley steps from side to
    side along strike. The flanks rise at the border faults and fall away over
    RIFT_FLANK_M, the one behind the master fault higher than the other.
    """
    valley = across_m - RIFT_STEP * half_m * polarity
    floor = ridge_profile(np.abs(valley), half_m)
    behind = 0.5 * (1 + polarity * np.sign(valley))
    flanks = (
        _smoothstep(np.abs(valley), 0.6 * half_m, half_m)
        * np.exp(-np.maximum(np.abs(valley) - half_m, 0.0) / RIFT_FLANK_M)
        * (RIFT_LOW_FLANK + (1 - RIFT_LOW_FLANK) * behind)
    )
    return valley, floor, flanks


@dataclass(frozen=True, slots=True)
class OlderBelts:
    old: F64  # old orogens' uplift as a share of BELT_UPLIFT
    minor: F64  # minor belts' uplift as a share of MINOR_UPLIFT
    old_across_m: F64  # signed distance across the old orogens' axis
    old_half_m: F64  # their half-width
    old_side: F64  # ``Sutures.side`` of their plates


def older_belts(
    mesh: SphereMesh, coast_m: F64, seed: int, active_belts: F64, unrifted: F64
) -> OlderBelts:
    """Old orogens and minor belts, on the sutures of older plates.

    Old orogens (Urals, Appalachians, Caledonides) mark sutures of plates long
    since welded: the composite structure of an active belt, worn low and broad
    and without active basins. Minor ranges and fold belts (20-60 km) stand on
    the sutures of small terranes welded into the continents, a few hundred
    kilometres at a stretch. Both vary along strike as the great belts do.

    A younger structure cuts an older one: both end at a rift (``unrifted`` is 0
    on one), and a minor belt gives way where a greater belt stands.
    """
    p = mesh.xyz
    sutures = fossil_sutures(mesh, seed, OLD_PLATE_COUNT, 1)
    narrow, broad = OLD_HALF_WIDTH_M
    old_across, old_half, old_massif = strike_variation(
        p,
        seed + 7,
        sutures.across_m,
        narrow + (broad - narrow) * _smoothstep(fbm3(p, seed + 141, 3, 3.0), -0.4, 0.4),
        sutures.side,
    )
    old = (
        OLD_OROGEN_SHARE
        * old_massif
        * orogen_profile(old_across, old_half, p, seed + 7, sutures.side)
        * _smoothstep(sutures.convergence, *OLD_SUTURE_GATE)
        * _smoothstep(coast_m, 0.0, 150e3)
        * unrifted
    )
    terranes = fossil_sutures(mesh, seed, TERRANE_COUNT, 2)
    minor_across, minor_half, minor_massif = strike_variation(
        p,
        seed + 13,
        terranes.across_m,
        20e3 + 40e3 * _smoothstep(fbm3(p, seed + 161, 3, 8.0), -0.4, 0.4),
        terranes.side,
    )
    # Some minor belts are fold-and-thrust belts: en echelon anticlines ~45 km
    # apart (Valley and Ridge, Zagros at a coarser scale) rather than a single ridge.
    folds = fold_train(p, minor_across, seed, mesh.spacing_m)
    folded = _smoothstep(fbm3(p, seed + 262, 3, 3.0), 0.0, 0.3) * terranes.side
    greater = np.maximum(active_belts, old / OLD_OROGEN_SHARE)
    minor = (
        ridge_profile(np.abs(minor_across), 1.6 * minor_half * (1 + folded))
        * (1 - folded + folded * folds)
        * minor_massif
        * _smoothstep(terranes.convergence, *TERRANE_GATE)
        * _smoothstep(fbm3(p, seed + 212, 3, 2.5), *MINOR_GATE)
        * _smoothstep(coast_m, 0.0, 80e3)
        * unrifted
        * (1 - _smoothstep(greater, 0.1, 0.5))
    )
    return OlderBelts(old, minor, old_across, old_half, sutures.side)


@dataclass(frozen=True, slots=True)
class ProceduralForcing:
    uplift: F64  # m/yr over the whole history
    pulse_uplift: F64  # m/yr added in the final pulse window (swells)
    texture: F64  # dimensionless rock-erodibility variation (median ~1)
    uplift_texture: F64  # dimensionless uplift variation within regions (median ~1)
    basin_depth_m: F64  # flexural subsidence filled with sediment after erosion
    tectonics: Tectonics
    flood_basalt: F64  # 0..1 cover of flood-basalt plateaus (traps)


def procedural_forcing(mesh: SphereMesh, land: B, coast_m: F64, seed: int) -> ProceduralForcing:
    """Orogens on plate boundaries and older sutures, active margins and weak cratons.

    Earth's continents carry structure at every scale: a few great orogens
    (1,000s of km), many minor ranges and old fold belts (100s of km) and hill
    country between them. Forcing with only continental-scale structure erodes
    into a handful of huge, uniform plains and plateaus.

    Every belt follows a plate boundary, present or welded, so it runs as an
    open arc. Zero lines of noise close into rings and coil.
    """
    p = mesh.xyz
    # Great orogens rise where plates converge inside continents, with explicit
    # half-widths from Earth's ranges (Himalaya 150-350 km wide, Andes ~200 km,
    # Alps ~200 km) that grow with the closing rate.
    plates = plate_tectonics(mesh, land, coast_m, seed)
    closing = plates.convergence
    # Signed distance across strike, positive on the foreland side, bent and
    # varied along strike.
    across, major_half, massif = strike_variation(
        p, seed, plates.across_m, 50e3 + 80e3 * _smoothstep(closing, 0.01, 0.06), plates.side
    )
    segments = _smoothstep(closing, 0.004, 0.02) * (
        0.6 + 0.4 * _smoothstep(fbm3(p, seed + 151, 3, 3.5), -0.3, 0.3)
    )
    inland_fade = _smoothstep(coast_m, 0.0, 150e3)
    active_belts = (
        orogen_profile(across, major_half, p, seed, plates.side)
        * segments
        * massif
        * inland_fade
    )
    # Divergent boundaries inside continents open rift valleys with raised
    # shoulders (East Africa, Rhine Graben); the graben fills with sediment.
    opening = _smoothstep(-closing, 0.004, 0.02) * inland_fade
    rift_half = 25e3 + 20e3 * _smoothstep(-closing, 0.01, 0.04)
    polarity = plates.side * np.tanh(3.0 * fbm3(p, seed + 1511, 2, 14.0))
    rift_across, floor, flanks = rift_profile(across, rift_half, polarity)
    unrifted = 1 - ridge_profile(np.abs(rift_across), 3.0 * rift_half) * opening
    older = older_belts(mesh, coast_m, seed, active_belts, unrifted)
    minor = older.minor
    belts = np.maximum(active_belts, older.old)
    # A few great orogens carry a high plateau on their hinterland side (Tibet
    # 1,000 km wide, Altiplano 350-400 km).
    plateau = (
        ridge_profile(np.abs(across + 2.2 * major_half), 2.6 * major_half)
        * plates.side
        * segments
        * _smoothstep(fbm3(p, seed + 171, 3, 2.0), 0.05, 0.35)
        * _smoothstep(coast_m, 100e3, 400e3)
    )
    # Broad swells and basins (dynamic topography, old uplifted shields) lift
    # whole regions by hundreds of metres over 1,000-3,000 km.
    swell_field = fbm3(p, seed + 181, 3, 2.0)
    swell = _smoothstep(swell_field, -0.05, 0.45)
    fine_warp = np.stack([fbm3(p, seed + 310 + k, 3, 4.0) for k in range(3)], axis=1)
    hill_ridged = 1 - np.abs(fbm3(p + 0.05 * fine_warp, seed + 121, 3, 12.0))
    hills = _smoothstep(hill_ridged, 0.65, 0.95) * _smoothstep(
        fbm3(p, seed + 222, 3, 3.5), *HILL_GATE
    )
    # Active-margin ranges (100-300 km wide: Andes, Coast Mountains) stand on
    # plates' leading edges and vary along strike; a uniform coastal band erodes
    # into a comb of identical valleys.
    gate = _smoothstep(plates.leading, *MARGIN_GATE)
    strike = _smoothstep(fbm3(p, seed + 232, 3, 6.0), -0.4, 0.4)
    # The floor deepens and shallows along strike, and the flanks rise into
    # massifs and fall to saddles.
    rift_floor = (
        floor * opening * (0.5 + 0.5 * _smoothstep(fbm3(p, seed + 1512, 3, 12.0), -0.4, 0.3))
    )
    rift_flanks = flanks * opening * massif
    margins = (
        gate
        * (0.35 + 0.65 * strike)
        * _smoothstep(coast_m, 20e3, 60e3)
        * (1 - _smoothstep(coast_m, 120e3, 250e3))
    )
    # Uniform uplift erodes into a smooth dome with radial drainage. Inherited
    # structure (warps, faults, lithology) breaks that symmetry from 100 to 2000 km.
    uplift_texture = np.exp(UPLIFT_TEXTURE * fbm3(p, seed + 505, 6, 3.0, 0.6))
    # The marginal swell sits a varying distance inland, not on a ring.
    inland = coast_m * np.exp(0.4 * fbm3(p, seed + 606, 3, 4.0))
    traps = flood_basalts(mesh, land, coast_m, plates)
    craton = CRATON_UPLIFT * cratonic_profile(inland) * uplift_texture
    slow = SWELL_UPLIFT * swell * uplift_texture
    ranges = (
        PLATEAU_UPLIFT * plateau
        + BELT_UPLIFT * belts
        + MINOR_UPLIFT * minor
        + MARGIN_UPLIFT * margins
        + RIFT_FLANK_UPLIFT * rift_flanks
    )
    traps = traps * (1 - _smoothstep(ranges, *TRAP_STRIP_UPLIFT))
    full, edge = (
        np.quantile(swell_field[land], (PLATFORM_FULL, PLATFORM_EDGE)) if land.any() else (0, 0)
    )
    platform = (
        _smoothstep(-swell_field, -edge, -full - 1e-9)
        * (1 - _smoothstep(ranges, *PLATFORM_BOUND_UPLIFT))
        * (1 - np.clip(4 * traps, 0.0, 1.0))
    )
    uplift = craton + (1 - SLOW_PULSE_SHARE) * slow + ranges + HILL_UPLIFT * hills * (1 - platform)
    active = np.clip(np.maximum(np.maximum(belts, minor), margins), 0.0, 1.0)
    # Lithology varies down to ~30 km; without it rivers run straight and parallel
    # down every uniform slope.
    lithology = np.exp(1.1 * fbm3(p, seed + 404, 7, 3.0, 0.6))
    orogen_zone = ridge_profile(np.abs(across), 3.0 * major_half) * segments * inland_fade
    texture = (
        lithology
        * (1 - (1 - TRAP_ERODIBILITY) * traps)
        * strike_lithology(
            across, major_half, orogen_zone, 3.0 * fbm3(p, seed + 272, 3, 8.0), plates.side
        )
        * strike_lithology(
            older.old_across_m,
            older.old_half_m,
            ridge_profile(np.abs(older.old_across_m), 3.0 * older.old_half_m)
            * (older.old > 0.1 * OLD_OROGEN_SHARE),
            3.0 * fbm3(p, seed + 274, 3, 8.0),
            older.old_side,
        )
        * (SHIELD_ERODIBILITY + (1 - SHIELD_ERODIBILITY) * active)
    )
    # Mountain loads flex the crust down in front of a range (foreland basins:
    # Indo-Gangetic, Po, Mesopotamia, ~200-400 km wide) and between parallel
    # ranges (intermontane basins); rivers fill them into flat alluvial plains.
    foreland = ridge_profile(np.abs(across - 3.2 * major_half), 1.6 * major_half)
    intermontane = ridge_profile(np.abs(across + 0.85 * major_half), 0.35 * major_half)
    basin_depth = np.maximum(
        (FORELAND_DEPTH_M * foreland + INTERMONTANE_DEPTH_M * intermontane)
        * plates.side
        * segments
        * inland_fade
        * (1 - active_belts)
        + RIFT_DEPTH_M * rift_floor,
        PLATFORM_DEPTH_M * platform,
    )
    return ProceduralForcing(
        np.where(land, uplift, 0.0),
        np.where(land, SLOW_PULSE_SHARE * slow / PLATEAU_PULSE_FRACTION, 0.0),
        texture,
        uplift_texture,
        np.where(land, basin_depth, 0.0),
        plates,
        traps,
    )


@dataclass(frozen=True, slots=True)
class RegionIntent:
    """Soft elevation target and rock behaviour for one resolved geology region."""

    name: str
    character: str
    target_m: float
    statistic: str  # "mean", "median" or "p90"
    transition_km: float
    erodibility: float
    age_factor: float


def region_intent(profile: GeologyProfile, name: str) -> RegionIntent | None:
    landform: LandformSettings | None = profile.landform
    if landform is not None:
        character, base, relief, transition = (
            landform.character, landform.elevation_m, landform.relief_m, landform.transition_km
        )
    elif profile.setting in SETTING_INTENT:
        character, base, relief, transition = SETTING_INTENT[profile.setting]
    else:
        return None
    age_factor = 1.0
    if profile.rejuvenation_age_ma is not None and character in ("mountains", "hills"):
        # Older mountain building leaves lower, smoother residual relief.
        age_factor = max(0.12, exp(-profile.rejuvenation_age_ma / OROGEN_DECAY_MYR))
    relief *= age_factor
    statistic, target = {
        "plain": ("mean", base),
        "hills": ("mean", base + 0.4 * relief),
        "plateau": ("median", base),
        "mountains": ("p90", base + 0.75 * relief),
    }[character]
    erodibility = SETTING_ERODIBILITY.get(profile.setting, 1.0)
    if profile.crust_age_ma is not None and profile.crust_age_ma > OLD_CRUST_MA:
        erodibility *= OLD_CRUST_ERODIBILITY
    return RegionIntent(name, character, target, statistic, transition, erodibility, age_factor)


@dataclass(frozen=True, slots=True)
class GeologyRegions:
    region: I64  # index per node; -1 for water or land outside every region
    intents: tuple[RegionIntent | None, ...]
    names: tuple[str, ...]
    ids: tuple[str, ...]
    settings: tuple[str, ...]


def geology_regions(
    world: WorldMap, recipe: WorldGeologyRecipe, mesh: SphereMesh, land: B
) -> GeologyRegions:
    coverage = resolve_geology(world, recipe)
    x, y = node_source_xy(world.project.frame, mesh)
    region = np.full(mesh.size, -1, dtype=np.int64)
    for index, item in enumerate(coverage.regions):
        shapely.prepare(item.geometry)
        inside = land & (region < 0) & np.asarray(shapely.contains_xy(item.geometry, x, y))
        region[inside] = index
    # Land nodes exactly on region boundaries take a neighbour's region.
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    for _ in range(4):
        missing = land & (region < 0)
        if not missing.any():
            break
        donor = np.full(mesh.size, -1, dtype=np.int64)
        candidate = missing[src] & (region[mesh.nbr] >= 0)
        donor[src[candidate]] = region[mesh.nbr[candidate]]
        region = np.where(missing & (donor >= 0), donor, region)
    return GeologyRegions(
        region,
        tuple(region_intent(r.profile, r.name) for r in coverage.regions),
        tuple(r.name for r in coverage.regions),
        tuple(r.id for r in coverage.regions),
        tuple(r.profile.setting for r in coverage.regions),
    )


@dataclass(frozen=True, slots=True)
class Forcing:
    """Per-node erosion forcing for one evolution (SI units)."""

    steady_uplift: F64  # m/yr over the whole history
    pulse_uplift: F64  # m/yr added in the final pulse window
    erodibility: F64
    procedural: B
    basin_depth_m: F64 | None = None  # filled after erosion (see fill_basins)
    tectonics: Tectonics | None = None
    flood_basalt: F64 | None = None  # 0..1 trap cover (display: dark soils, terraces)


def build_forcing(
    mesh: SphereMesh,
    land: B,
    coast_m: F64,
    regions: GeologyRegions | None,
    scale: F64,
    seed: int,
    base_erodibility: float,
    duration_yr: float,
) -> Forcing:
    """Combine procedural and authored forcing; ``scale`` multiplies each region's uplift."""
    procedural = procedural_forcing(mesh, land, coast_m, seed)
    steady = np.zeros(mesh.size)
    pulse = np.zeros(mesh.size)
    factor = np.ones(mesh.size)
    transition = np.zeros(mesh.size)
    automatic = land.copy() if regions is None else land & (regions.region < 0)
    pulse_years = PLATEAU_PULSE_FRACTION * duration_yr
    for index, intent in enumerate(() if regions is None else regions.intents):
        assert regions is not None
        nodes = regions.region == index
        if intent is None:
            automatic |= nodes
            continue
        target = max(intent.target_m, 20.0)
        if intent.character == "plateau":
            # Late block uplift leaves a little-dissected surface with incised edges.
            steady[nodes] = 2e-5 * scale[index]
            pulse[nodes] = target / pulse_years * scale[index]
        else:
            steady[nodes] = target / REFERENCE_RELIEF_M_PER_MM_YR * 1e-3 * scale[index]
            if intent.character in ("plain", "hills"):
                steady[nodes] *= cratonic_profile(coast_m[nodes])
        factor[nodes] = intent.erodibility
        transition[nodes] = intent.transition_km * 1e3
    steady = np.where(automatic, procedural.uplift, steady * procedural.uplift_texture)
    pulse = np.where(automatic, procedural.pulse_uplift, pulse)
    authored = land & ~automatic
    if np.any(authored):
        half = float(np.median(transition[authored])) / 2
        steady = smooth_over_land(mesh, steady, land, half)
        pulse = smooth_over_land(mesh, pulse, land, half)
        factor = smooth_over_land(mesh, factor, land, half)
    erodibility = base_erodibility * factor * procedural.texture
    basin_depth = np.where(automatic, procedural.basin_depth_m, 0.0)
    return Forcing(
        steady, pulse, erodibility, automatic, basin_depth, procedural.tectonics,
        np.where(automatic, procedural.flood_basalt, 0.0),
    )


def fan_height_m(distance_m: F64) -> F64:
    """Height (m) of an alluvial fan above its plain at ``distance_m`` from the range's foot.

    The integral of a fall of FAN_SLOPE * (distance / FAN_SCALE_M)^-FAN_EXPONENT
    from ``distance_m`` out to FAN_REACH_M: about 225 m at the foot, 80 m 15 km out.
    """
    d = np.clip(distance_m, 0.0, FAN_REACH_M)
    k = FAN_SLOPE * FAN_SCALE_M**FAN_EXPONENT / (1 - FAN_EXPONENT)
    return k * (FAN_REACH_M ** (1 - FAN_EXPONENT) - d ** (1 - FAN_EXPONENT))


def alluvial_fans(mesh: SphereMesh, water: B, depth_m: F64, plain: F64, flooded: B) -> F64:
    """Height (m) of the fans on a filled plain, by distance from the foot of its ranges.

    The foot is where the flooded plain meets ground standing above it that
    reaches land beside the basin: Earth's piedmonts were measured from the foot
    of the slopes, and the basin's own margin lies further up, where its sunk
    hills taper. Hills standing in the plain grow no fans. A fan stands at most
    FAN_RELIEF_SHARE of the nearest range's height above the plain.
    """
    basin = ~water & (depth_m > 0)
    upland = ~water & (depth_m <= 0)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    beside = upland[src] & basin[mesh.nbr]
    dry = ~water & ~flooded
    linked = dry[src] & dry[mesh.nbr]
    _, part = connected_components(
        coo_matrix(
            (np.ones(int(linked.sum())), (src[linked], mesh.nbr[linked])),
            shape=(mesh.size, mesh.size),
        ),
        directed=False,
    )
    ranges = np.zeros(int(part.max()) + 1, dtype=bool)
    ranges[part[upland]] = True
    foot = dry[src] & ranges[part[src]] & flooded[mesh.nbr]
    if not beside.any() or not foot.any():
        return np.zeros(mesh.size)
    relief = np.zeros(mesh.size)
    np.maximum.at(relief, src[beside], plain[src[beside]] - plain[mesh.nbr[beside]])
    fronts = np.unique(src[beside])
    _, owner = multi_source_nearest(fronts, fronts, mesh.ptr, mesh.nbr, mesh.length_m)
    feet = np.unique(src[foot])
    distance, _ = multi_source_nearest(feet, feet, mesh.ptr, mesh.nbr, mesh.length_m)
    # The foot lies midway between the last node above the plain and the plain's first.
    height = np.minimum(
        fan_height_m(np.maximum(distance - 0.5 * mesh.spacing_m, 0.0)),
        FAN_RELIEF_SHARE * np.maximum(relief[np.maximum(owner, 0)], 0.0),
    )
    return np.where(flooded & (owner >= 0) & np.isfinite(distance), height, 0.0)


def drainage(mesh: SphereMesh, water: B, h: F64) -> tuple[I64, F64]:
    """Each land node's steepest receiver on ``h`` and the area it drains (m²)."""
    receiver, _ = steepest_receivers(
        h, water, mesh.ptr, mesh.nbr, mesh.length_m, np.full(mesh.size, -1, np.int64)
    )
    land = np.flatnonzero(~water)
    order = land[np.argsort(h[land], kind="stable")]
    return receiver, accumulate(order, receiver, water, mesh.area_m2.astype(np.float64))


def plain_grade(mesh: SphereMesh, water: B, h: F64, seed: int) -> F64:
    """The gradient each node's plain falls at, by the area it drains on ``h``."""
    _, area = drainage(mesh, water, h)
    land = np.flatnonzero(~water)
    spread = fbm3(mesh.xyz, seed, 3, PLAIN_SPREAD_FREQUENCY)
    spread = spread / max(float(np.std(spread[land])), 1e-9) if land.size else spread
    grade = (
        PLAIN_HEAD_SLOPE
        * np.exp(PLAIN_SPREAD * spread)
        * (area / PLAIN_HEAD_AREA_M2) ** -PLAIN_SLOPE_EXPONENT
    )
    return np.maximum(grade, PLAIN_SLOPE)


def delta_plains(mesh: SphereMesh, water: B, h: F64) -> F64:
    """How far low ground near each big river's mouth on ``h`` sinks to hold its delta
    plain: fully within two thirds of the delta's radius, less towards its edge."""
    receiver, area = drainage(mesh, water, h)
    mouth = ~water & (receiver >= 0) & water[np.maximum(receiver, 0)] & (area >= DELTA_MIN_AREA_M2)
    depth = np.zeros(mesh.size)
    mouths = np.flatnonzero(mouth)
    if not mouths.size:
        return depth
    radius = np.minimum(
        DELTA_RADIUS_M * (area[mouths] / DELTA_REF_AREA_M2) ** DELTA_RADIUS_EXPONENT,
        DELTA_MAX_RADIUS_M,
    )
    low = ~water & (h < DELTA_MAX_HEIGHT_M)
    tree = KDTree(mesh.xyz)
    for i, r in zip(mouths, radius, strict=True):
        near = np.asarray(tree.query_ball_point(mesh.xyz[i], r / mesh.radius_m), dtype=np.int64)
        near = near[low[near]]
        d = np.arccos(np.clip(mesh.xyz[near] @ mesh.xyz[i], -1.0, 1.0)) * mesh.radius_m
        sink = (h[near] + 5.0) * np.clip(1.5 * (1 - d / r), 0.0, 1.0)
        depth[near] = np.maximum(depth[near], sink)
    return depth


def fill_basins(
    mesh: SphereMesh, water: B, h: F64, depth_m: F64, seed: int, delta_m: F64
) -> F64:
    """Sink flexural basins and delta plains (``delta_m``) and fill them with sediment
    from their spill level.

    A basin's plain rises away from where it spills at an alluvial gradient
    (``plain_grade``), steeper where it drains less, so it carries shallow valleys,
    and keeps ALLUVIAL_RELIEF of the original relief above it; a delta plain rises
    from the sea at PLAIN_SLOPE. Alluvial fans then rise from basin plains towards
    the ranges beside them (``alluvial_fans``), as Earth's piedmonts do, so rivers
    leave a range down its fans and gather along the basin axis; a delta stays
    graded to the sea. Note this also fills every other closed depression; lakes
    come from young depressions instead.
    """
    basin = depth_m
    depth_m = np.maximum(basin, delta_m)
    sunk = np.where(water, h, np.maximum(h - depth_m, 1.0))
    grade = np.where(delta_m > 0, PLAIN_SLOPE, plain_grade(mesh, water, h, seed))
    slope = np.where(depth_m > 0, grade, 0.0)
    filled = graded_flood(sunk, water, mesh.ptr, mesh.nbr, mesh.length_m, slope, 1e-3)
    flooded = ~water & (depth_m > 0) & (filled > sunk + 1e-2)
    plain = filled + ALLUVIAL_RELIEF * np.maximum(h - filled, 0.0)
    # Sediment aggrades above old valley floors; outside basins nothing changes.
    # A second fill keeps the plain well drained (no lakes from the plain alone),
    # graded too.
    surface = np.where(water | (depth_m <= 0), h, plain)
    drained = graded_flood(surface, water, mesh.ptr, mesh.nbr, mesh.length_m, slope, 1e-3)
    fans = alluvial_fans(mesh, water, depth_m, drained, flooded & (basin > 0))
    if not fans.any():
        return drained
    # Rivers cut through fans that dam a plain's outlet; ranges are not cut, and
    # what that leaves closed fills. Refilled alone, a plain behind a fan-raised
    # outlet lay level again; cut anywhere, a few plains breached ridges to new
    # outlets by up to 90 m.
    raised = drained + fans
    cut = priority_breach(raised, water, mesh.ptr, mesh.nbr, 1e-3)
    cut = np.where(depth_m > 0, cut, np.maximum(cut, drained))
    return graded_flood(cut, water, mesh.ptr, mesh.nbr, mesh.length_m, slope, 1e-3)


def measure_regions(h: F64, regions: GeologyRegions) -> tuple[float | None, ...]:
    values: list[float | None] = []
    for index, intent in enumerate(regions.intents):
        z = h[regions.region == index]
        if intent is None or not len(z):
            values.append(None)
        elif intent.statistic == "p90":
            values.append(float(np.percentile(z, 90)))
        elif intent.statistic == "median":
            values.append(float(np.median(z)))
        else:
            values.append(float(np.mean(z)))
    return tuple(values)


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


