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

from dataclasses import dataclass, replace
from math import exp

import numpy as np
import shapely
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree
from scipy.special import ndtri
from shapely.geometry import Polygon
from shapely.ops import unary_union

from map_maker.terrain.domain.landforms import LandformSettings
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import GeologyProfile, WorldGeologyRecipe
from map_maker.terrain.pipeline.planet_highlands import (
    HIGHLAND_LIFT,
    collision_highlands,
    held_lift,
)
from map_maker.terrain.pipeline.planet_kernels import (
    accumulate,
    graded_flood,
    multi_source_distance,
    multi_source_nearest,
    priority_breach,
    steepest_receivers,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import fbm3
from map_maker.terrain.pipeline.planet_tectonics import (
    Tectonics,
    fossil_sutures,
    margin_leading,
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
# The swell stands above half its height on this share of every world's land, rising
# over SWELL_RAMP of its noise field on either side of that quantile, so the land it
# lifts above 1 km does not follow the seed. 0.27 is the median share of eight
# realisations of Earth's land whose heights fit Earth's (ADR-0144).
SWELL_LAND_SHARE = 0.27
SWELL_RAMP = 0.25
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
# The foreland basin's axis and half-width across strike, in main half-widths.
FORELAND_OFFSET = 3.2
FORELAND_HALF = 1.6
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
# A headwater draining just its own cell would copy the mesh's irregular cell
# sizes into the plain. Limit the grade there without changing the routed area.
PLAIN_AREA_FLOOR_M2 = 300e6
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
# Belts keep one height along strike. Noise in their height (massifs and saddles), in
# where they end (gaps) and in their segments' strength broke ranges into pieces where
# Earth's run on (continuity at 400 km, R11); the erosion still raises massifs and cuts
# passes. BELT_HEIGHT and SEGMENT_HEIGHT are the land means of the noises they
# replace (measured on Aethelara's land at 200k, two seeds: belt height 0.546 / 0.591
# for active belts, 0.511 / 0.563 for old orogens, 0.516 / 0.575 for minor belts;
# segments 0.784 / 0.806), so the belts keep their uplift.
BELT_HEIGHT = 0.55
SEGMENT_HEIGHT = 0.795
# Active-margin ranges stand as one crest on a leading coast, in Earth's shape (trench
# coasts on GLO-90, 3.6M samples): the first crest stands 62 / 100 / 138 / 175 / 212 km
# from the coast at p10 / p25 / p50 / p75 / p90, and a crest is 95 km wide at half
# height, 69 km to seaward and 119 km inland. On land narrower than about 400 km it
# stands at 43-45 % of the width. The crest stands CREST_DISTANCE_M from the coast:
# varying slowly along the coast as a normal of this mean and spread (quartiles 100 /
# 200 km), no nearer than the floor, the middle of the coastal fade, and at most
# CREST_WIDTH_SHARE of the land's width. The width is twice the largest coast distance
# reachable over land within CREST_WIDTH_REACH_M. Margins follow the plate edge's arc,
# not the coast's bays and headlands, so distances are taken from the coast smoothed
# over MARGIN_COAST_SMOOTHING_M. The crest holds the uplift a band 60-120 km inland
# carried before, which the high-ground gate was fitted with (MARGIN_GATE).
CREST_DISTANCE_M = (150e3, 74e3)  # mean and standard deviation along the coast
CREST_DISTANCE_FLOOR_M = 40e3
CREST_WIDTH_SHARE = 0.45
CREST_WIDTH_REACH_M = 400e3
CREST_HALF_WIDTH_M = (69e3, 119e3)  # at half height: seaward, inland
MARGIN_COAST_SMOOTHING_M = 150e3
# Points of the coarse sphere on which the coast is smoothed (about 90 km apart on a
# 6,000 km planet).
SMOOTH_COAST_POINTS = 60_000
# ridge_profile(x, h) stands at half height at x = RIDGE_HALF_HEIGHT h.
RIDGE_HALF_HEIGHT = 0.625
# Flood basalts are hard rock that neither rises nor stands high on its own: on shields
# Earth's traps stand 0.4-0.9 km (Deccan, Siberian, Parana, Columbia River), higher
# only on other uplift (the Ethiopian and Emeishan traps). Ranges rising faster than
# these rates (m/yr: 30 to 100 m/Myr) exhume a lava pile 1-2 km thick within a 30 Myr
# run; the rock beneath then sets erodibility.
TRAP_STRIP_UPLIFT = (3e-5, 1e-4)
TRAP_ERODIBILITY = 0.35
TRAP_RADIUS_M = 450e3
TRAP_AGE_MYR = 65.0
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


def edge_distance(mesh: SphereMesh, src: I64, side: B, edges: B) -> F64:
    """Graph distance (m) within ``side`` from the midpoints of ``edges``, which leave it."""
    seed = np.full(mesh.size, np.inf)
    np.minimum.at(seed, src[edges], 0.5 * mesh.length_m[edges])
    seeds = np.flatnonzero(np.isfinite(seed))
    length = np.where(side[src] & side[mesh.nbr], mesh.length_m, np.inf)
    return multi_source_distance(seeds, seed[seeds], mesh.ptr, mesh.nbr, length)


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
) -> tuple[F64, F64]:
    """Along-strike variety of a mountain belt: (bent across distance, half-width).

    A single cross-section swept along a 3,000-5,000 km plate boundary erodes
    into an evenly high wall with rail-like parallel valleys. Real belts vary
    along strike:
    * the crest bends and wanders (~400 km) and steps sideways between en
      echelon segments (Zagros, Tien Shan, the Andean oroclines);
    * width changes two- to threefold (Andes ~200 km, ~700 km at the Altiplano).

    The height stays (BELT_HEIGHT). The bend and the steps go to one side of the
    boundary, so they fade with ``side`` (``Tectonics.side``) where the nearest
    boundary changes.
    """
    bend = 0.8 * half_width_m * fbm3(p, seed + 1501, 3, 14.0)
    step = 0.9 * half_width_m * np.tanh(3.0 * fbm3(p, seed + 1502, 2, 7.0))
    half = half_width_m * (0.6 + 0.8 * _smoothstep(fbm3(p, seed + 1503, 3, 6.0), -0.4, 0.4))
    return across_m - side * (bend + step), half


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
    kilometres at a stretch. Both vary along strike, which active belts do not.

    A younger structure cuts an older one: both end at a rift (``unrifted`` is 0
    on one), and a minor belt gives way where a greater belt stands.
    """
    p = mesh.xyz
    sutures = fossil_sutures(mesh, seed, OLD_PLATE_COUNT, 1)
    narrow, broad = OLD_HALF_WIDTH_M
    old_across, old_half = strike_variation(
        p,
        seed + 7,
        sutures.across_m,
        narrow + (broad - narrow) * _smoothstep(fbm3(p, seed + 141, 3, 3.0), -0.4, 0.4),
        sutures.side,
    )
    old = (
        OLD_OROGEN_SHARE
        * BELT_HEIGHT
        * orogen_profile(old_across, old_half, p, seed + 7, sutures.side)
        * _smoothstep(sutures.convergence, *OLD_SUTURE_GATE)
        * _smoothstep(coast_m, 0.0, 150e3)
        * unrifted
    )
    terranes = fossil_sutures(mesh, seed, TERRANE_COUNT, 2)
    minor_across, minor_half = strike_variation(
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
        * BELT_HEIGHT
        * _smoothstep(terranes.convergence, *TERRANE_GATE)
        * _smoothstep(fbm3(p, seed + 212, 3, 2.5), *MINOR_GATE)
        * _smoothstep(coast_m, 0.0, 80e3)
        * unrifted
        * (1 - _smoothstep(greater, 0.1, 0.5))
    )
    return OlderBelts(old, minor, old_across, old_half, sutures.side)


def smooth_coast(mesh: SphereMesh, land: B, radius_m: float) -> tuple[B, F64]:
    """Land smoothed over ``radius_m`` and its coast distance (m).

    A node is smoothed land where more than half of the mesh within ``radius_m``
    is land, counted on a coarse Fibonacci sphere and carried to the node from its
    three nearest coarse points, weighted by inverse distance.
    """
    if not land.any():
        return land.copy(), coast_distance(mesh, land)
    k = np.arange(SMOOTH_COAST_POINTS) + 0.5
    z = 1 - 2 * k / SMOOTH_COAST_POINTS
    phi = np.pi * (1 + 5**0.5) * k
    r = np.sqrt(1 - z * z)
    coarse = np.stack([r * np.cos(phi), r * np.sin(phi), z], axis=1)
    reach = radius_m / mesh.radius_m
    found = KDTree(mesh.xyz).query_ball_point(coarse, reach, return_length=True, workers=-1)
    on_land = KDTree(mesh.xyz[land]).query_ball_point(
        coarse, reach, return_length=True, workers=-1
    )
    share = np.asarray(on_land) / np.maximum(np.asarray(found), 1)
    distance, nearest = KDTree(coarse).query(mesh.xyz, k=3, workers=-1)
    weight = 1 / np.maximum(distance, 1e-9)
    smoothed = (share[nearest] * weight).sum(axis=1) / weight.sum(axis=1) > 0.5
    return smoothed, coast_distance(mesh, smoothed)


def land_reach(mesh: SphereMesh, land: B, coast_m: F64, reach_m: float) -> F64:
    """The largest coast distance (m) reachable over ``land`` within ``reach_m``.

    Twice it is the width of the land there. The reach is walked in steps of the
    mesh spacing; off ``land`` it is 0.
    """
    value = np.where(land, coast_m, -np.inf)
    starts = mesh.ptr[:-1]
    for _ in range(max(1, round(float(reach_m / mesh.spacing_m)))):
        widest = np.maximum.reduceat(value[mesh.nbr], starts)
        value = np.where(land, np.maximum(value, widest), -np.inf)
    return np.where(land, value, 0.0)


def _margin_band(mesh: SphereMesh, coast_m: F64, seed: int, plates: Tectonics) -> F64:
    """The deformed margin: a band 60-120 km inland of the raw leading coasts, varied
    along strike, as a share of MARGIN_UPLIFT.

    It serves twice. Its volume is the uplift the margin ranges hold: the high-ground
    gate (MARGIN_GATE, MARGIN_UPLIFT) was fitted with it, and the crest keeps that
    land-mean uplift. And it is the margin's weight in the rock texture: a range's
    crest is not weaker rock than the margin it stands in (arc cores are batholiths),
    so where the crest stands does not soften the rock it raises.
    """
    return (
        _smoothstep(plates.leading, *MARGIN_GATE)
        * (0.35 + 0.65 * _smoothstep(fbm3(mesh.xyz, seed + 232, 3, 6.0), -0.4, 0.4))
        * _smoothstep(coast_m, 20e3, 60e3)
        * (1 - _smoothstep(coast_m, 120e3, 250e3))
    )


def margin_ranges(
    mesh: SphereMesh, land: B, coast_m: F64, seed: int, plates: Tectonics, band: F64
) -> F64:
    """Active-margin ranges (Andes, Coast Mountains), as a share of MARGIN_UPLIFT.

    One crest stands on each leading coast at CREST_DISTANCE_M from the smoothed
    coast, with Earth's half-widths (CREST_HALF_WIDTH_M). Its height varies slowly
    along the arc and fades within 20-60 km of the coast itself. The ranges hold
    the land-mean uplift of ``band``, the band they replaced (``_margin_band``).
    """
    p = mesh.xyz
    w = mesh.area_m2
    land_s, coast_s = smooth_coast(mesh, land, MARGIN_COAST_SMOOTHING_M)
    gate = _smoothstep(margin_leading(mesh, land_s, coast_s, plates), *MARGIN_GATE)
    leading = land & (gate > 0)
    # Seed offset 232 is shared with the band's strike noise (and the sea floor's copy
    # of it), as the crest was scored; octaves and frequency differ.
    height = 0.35 + 0.65 * _smoothstep(fbm3(p, seed + 232, 2, 2.0), -0.4, 0.4)
    stem = np.where(land, gate * height * _smoothstep(coast_m, 20e3, 60e3), 0.0)
    # The distance varies slowly along the coast, as a normal by the rank of a noise.
    mean, spread = CREST_DISTANCE_M
    order = np.argsort(fbm3(p[leading], seed + 233, 2, 2.0), kind="stable")
    rank = np.empty(len(order))
    rank[order] = (np.arange(len(order)) + 0.5) / max(len(order), 1)
    distance = np.full(mesh.size, mean)
    distance[leading] = mean + spread * ndtri(rank)
    distance = np.minimum(
        np.maximum(distance, CREST_DISTANCE_FLOOR_M),
        2 * CREST_WIDTH_SHARE * land_reach(mesh, land_s, coast_s, CREST_WIDTH_REACH_M),
    )
    across = np.where(land_s, coast_s, -coast_s) - distance
    seaward, inland = CREST_HALF_WIDTH_M
    crest = stem * ridge_profile(
        np.abs(across), np.where(across < 0, seaward, inland) / RIDGE_HALF_HEIGHT
    )
    total = float((crest * w)[land].sum())
    return crest * (float((band * w)[land].sum()) / total) if total > 0 else crest


@dataclass(frozen=True, slots=True)
class ProceduralForcing:
    uplift: F64  # m/yr over the whole history
    pulse_uplift: F64  # m/yr added in the final pulse window (swells)
    texture: F64  # dimensionless rock-erodibility variation (median ~1)
    uplift_texture: F64  # dimensionless uplift variation within regions (median ~1)
    basin_depth_m: F64  # flexural subsidence filled with sediment after erosion
    tectonics: Tectonics
    flood_basalt: F64  # 0..1 cover of flood-basalt plateaus (traps)
    shield_rock: F64  # texture factor (<= 1) that turns the ranges' rock to shield rock
    highland_weight: F64  # 0..1 collision highlands (``planet_highlands``)
    highland_height_m: F64  # their target height; 0 outside


def procedural_forcing(
    mesh: SphereMesh, land: B, coast_m: F64, seed: int, highland_seed: int
) -> ProceduralForcing:
    """Orogens on plate boundaries and older sutures, active margins and weak cratons.

    Earth's continents carry structure at every scale: a few great orogens
    (1,000s of km), many minor ranges and old fold belts (100s of km) and hill
    country between them. Forcing with only continental-scale structure erodes
    into a handful of huge, uniform plains and plateaus.

    Every belt follows a plate boundary, present or welded, so it runs as an
    open arc. Zero lines of noise close into rings and coil.

    Behind long collision belts with land on both sides, collision highlands
    (``planet_highlands``, seeded by ``highland_seed``) replace the plateau term and the
    basins under them.
    """
    p = mesh.xyz
    # Great orogens rise where plates converge inside continents, with explicit
    # half-widths from Earth's ranges (Himalaya 150-350 km wide, Andes ~200 km,
    # Alps ~200 km) that grow with the closing rate.
    plates = plate_tectonics(mesh, land, coast_m, seed)
    closing = plates.belt_convergence
    # Signed distance across strike, positive on the foreland side, bent and
    # varied along strike.
    across, major_half = strike_variation(
        p, seed, plates.across_m, 50e3 + 80e3 * _smoothstep(closing, 0.01, 0.06), plates.side
    )
    segments = _smoothstep(closing, 0.004, 0.02) * SEGMENT_HEIGHT
    inland_fade = _smoothstep(coast_m, 0.0, 150e3)
    active_belts = (
        orogen_profile(across, major_half, p, seed, plates.side)
        * segments
        * BELT_HEIGHT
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
    # Long collisions with land on both sides carry broad highlands behind the belt.
    highlands = collision_highlands(
        mesh, land, coast_m, plates, across, major_half,
        (FORELAND_OFFSET + FORELAND_HALF) * major_half, highland_seed,
    )
    # Other great orogens carry a narrower plateau on their hinterland side
    # (Altiplano 350-400 km); along a stretch that carries a highland it gives way.
    plateau = (
        ridge_profile(np.abs(across + 2.2 * major_half), 2.6 * major_half)
        * plates.side
        * segments
        * _smoothstep(fbm3(p, seed + 171, 3, 2.0), 0.05, 0.35)
        * _smoothstep(coast_m, 100e3, 400e3)
        * (1 - highlands.cover)
    )
    # Broad swells and basins (dynamic topography, old uplifted shields) lift
    # whole regions by hundreds of metres over 1,000-3,000 km.
    swell_field = fbm3(p, seed + 181, 3, 2.0)
    middle = float(np.quantile(swell_field[land], 1 - SWELL_LAND_SHARE)) if land.any() else 0.2
    swell = _smoothstep(swell_field, middle - SWELL_RAMP, middle + SWELL_RAMP)
    fine_warp = np.stack([fbm3(p, seed + 310 + k, 3, 4.0) for k in range(3)], axis=1)
    hill_ridged = 1 - np.abs(fbm3(p + 0.05 * fine_warp, seed + 121, 3, 12.0))
    hills = _smoothstep(hill_ridged, 0.65, 0.95) * _smoothstep(
        fbm3(p, seed + 222, 3, 3.5), *HILL_GATE
    )
    # The floor deepens and shallows along strike.
    rift_floor = (
        floor * opening * (0.5 + 0.5 * _smoothstep(fbm3(p, seed + 1512, 3, 12.0), -0.4, 0.3))
    )
    rift_flanks = flanks * opening * BELT_HEIGHT
    band = _margin_band(mesh, coast_m, seed, plates)
    margins = margin_ranges(mesh, land, coast_m, seed, plates, band)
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
    # The margin's rock is the band's, not the crest's (``_margin_band``).
    active = np.clip(np.maximum(np.maximum(belts, minor), band), 0.0, 1.0)
    ranges_rock = SHIELD_ERODIBILITY + (1 - SHIELD_ERODIBILITY) * active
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
        * ranges_rock
    )
    # Mountain loads flex the crust down in front of a range (foreland basins:
    # Indo-Gangetic, Po, Mesopotamia, ~200-400 km wide) and between parallel
    # ranges (intermontane basins); rivers fill them into flat alluvial plains.
    # A highland lifts the flexural and platform basins under it out; a foreland basin
    # in front of the belt and rift floors stay.
    foreland = ridge_profile(
        np.abs(across - FORELAND_OFFSET * major_half), FORELAND_HALF * major_half
    )
    intermontane = ridge_profile(np.abs(across + 0.85 * major_half), 0.35 * major_half)
    lifted = 1 - highlands.weight
    basin_depth = np.maximum(
        (FORELAND_DEPTH_M * foreland + INTERMONTANE_DEPTH_M * intermontane)
        * plates.side
        * segments
        * inland_fade
        * (1 - active_belts)
        * lifted
        + RIFT_DEPTH_M * rift_floor,
        PLATFORM_DEPTH_M * platform * lifted,
    )
    return ProceduralForcing(
        np.where(land, uplift, 0.0),
        np.where(land, SLOW_PULSE_SHARE * slow / PLATEAU_PULSE_FRACTION, 0.0),
        texture,
        uplift_texture,
        np.where(land, basin_depth, 0.0),
        plates,
        traps,
        SHIELD_ERODIBILITY / ranges_rock,
        highlands.weight,
        highlands.height_m,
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
    # Erodibility factor (<= 1) where the generated ranges give way to a drawn one.
    shield_rock: F64 | None = None
    # Collision highlands: lift (m/yr) before the cap by height, and the target height.
    # ``evolve`` adds ``planet_highlands.held_lift`` of them to the uplift each step.
    highland_lift: F64 | None = None
    highland_height_m: F64 | None = None


def build_forcing(
    mesh: SphereMesh,
    land: B,
    coast_m: F64,
    regions: GeologyRegions | None,
    scale: F64,
    seed: int,
    base_erodibility: float,
    duration_yr: float,
    *,
    highland_seed: int,
    procedural: ProceduralForcing | None = None,
) -> Forcing:
    """Combine procedural and authored forcing; ``scale`` multiplies each region's uplift.

    Each authored province's weight is 1 inside it and falls to 0 across its own
    transition, half inside and half outside, by graph distance through land from its
    edge. Where the weights sum past 1 they are normalised; the procedural forcing
    takes what is left, so land beyond every transition keeps it exactly. The
    collision highlands' lift is procedural uplift: it takes the same share.
    ``procedural``, when given, is ``procedural_forcing`` of the same mesh, land and
    seeds, worked out once for several calls.
    """
    if procedural is None:
        procedural = procedural_forcing(mesh, land, coast_m, seed, highland_seed)
    automatic = land.copy() if regions is None else land & (regions.region < 0)
    steady = np.where(land, procedural.uplift, 0.0)
    pulse = np.where(land, procedural.pulse_uplift, 0.0)
    highland_lift = np.where(land, HIGHLAND_LIFT * procedural.highland_weight, 0.0)
    factor = np.ones(mesh.size)
    pulse_years = PLATEAU_PULSE_FRACTION * duration_yr
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    dry = land[src] & land[mesh.nbr]
    authored: list[tuple[I64, F64, F64, F64, float]] = []
    total = np.zeros(mesh.size)
    for index, intent in enumerate(() if regions is None else regions.intents):
        assert regions is not None
        inside = regions.region == index
        if intent is None:
            automatic |= inside
            continue
        if not inside.any():
            continue
        outside = land & ~inside
        signed = np.where(inside, np.inf, -np.inf)
        crossing = dry & inside[src] & outside[mesh.nbr]
        if crossing.any():
            into = edge_distance(mesh, src, inside, crossing)
            away = edge_distance(mesh, src, outside, dry & outside[src] & inside[mesh.nbr])
            signed = np.where(inside, into, -away)
        half = intent.transition_km * 1e3 / 2
        nodes = np.flatnonzero(land & (signed > -half))
        weight = _smoothstep(signed[nodes], -half, half)
        target = max(intent.target_m, 20.0)
        if intent.character == "plateau":
            # Late block uplift leaves a little-dissected surface with incised edges.
            up = np.full(nodes.size, 2e-5 * scale[index])
            lift = np.full(nodes.size, target / pulse_years * scale[index])
        else:
            up = np.full(nodes.size, target / REFERENCE_RELIEF_M_PER_MM_YR * 1e-3 * scale[index])
            if intent.character in ("plain", "hills"):
                up *= cratonic_profile(coast_m[nodes])
            lift = np.zeros(nodes.size)
        up *= procedural.uplift_texture[nodes]
        authored.append((nodes, weight, up, lift, intent.erodibility))
        total[nodes] += weight
    if authored:
        norm = np.maximum(total, 1.0)
        rest = 1 - total / norm
        steady *= rest
        pulse *= rest
        highland_lift *= rest
        factor = np.where(land, rest, 1.0)
        for nodes, weight, up, lift, erodibility in authored:
            share = weight / norm[nodes]
            steady[nodes] += share * up
            pulse[nodes] += share * lift
            factor[nodes] += share * erodibility
    erodibility = base_erodibility * factor * procedural.texture
    basin_depth = np.where(automatic, procedural.basin_depth_m, 0.0)
    return Forcing(
        steady, pulse, erodibility, automatic, basin_depth, procedural.tectonics,
        np.where(automatic, procedural.flood_basalt, 0.0), procedural.shield_rock,
        highland_lift, procedural.highland_height_m,
    )


def settled_forcing(forcing: Forcing, h: F64) -> Forcing:
    """``forcing`` with the collision highlands' lift that the surface ``h`` receives in
    its steady uplift, for what reads uplift after the evolution (regional tiles, the
    uplift map, the deltas' sediment)."""
    if forcing.highland_lift is None or forcing.highland_height_m is None:
        return forcing
    return replace(
        forcing,
        steady_uplift=forcing.steady_uplift
        + held_lift(forcing.highland_lift, forcing.highland_height_m, h),
        highland_lift=None,
        highland_height_m=None,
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
        * (np.maximum(area, PLAIN_AREA_FLOOR_M2) / PLAIN_HEAD_AREA_M2) ** -PLAIN_SLOPE_EXPONENT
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


def measure_regions(
    h: F64, regions: GeologyRegions, exclude: B | None = None
) -> tuple[float | None, ...]:
    """Each region's height by its statistic, leaving out ``exclude`` (drawn courses)."""
    values: list[float | None] = []
    for index, intent in enumerate(regions.intents):
        inside = regions.region == index
        z = h[inside if exclude is None else inside & ~exclude]
        if intent is None or not len(z):
            values.append(None)
        elif intent.statistic == "p90":
            values.append(float(np.percentile(z, 90)))
        elif intent.statistic == "median":
            values.append(float(np.median(z)))
        else:
            values.append(float(np.mean(z)))
    return tuple(values)
