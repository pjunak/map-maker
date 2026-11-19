"""What the land carries (LW-B1): the fields of the ground the rules of people read, and the
people a place supports at the baseline technology.

Ports ``e1_cover.fields`` (at mesh nodes) and ``civ.capacity`` of the research prototype
([rules](../../../../docs/strategy/living-world/rules.md); report: civilization on the
planet mesh, 2026-11-10).

* **Fields.** Effective water and summer warmth with the world-fixed mosaic and tree
  cover are those of land cover (``planet_cover.land_cover`` at level-1 slopes, ADR-0168);
  besides them the rules read gallery trees along dryland rivers, open ground, peat,
  floodplains and tidal flats.
* **Capacity.** Farming on arable land (warmth, water or irrigation from a river belt,
  gentle dry ground, deep basins and basalt soils), herding on open ground, fishing on
  coasts, forest living and forage, in persons per km². 55 persons per km² of arable
  ground is a declared calibration.

One people, as in the prototype; its needs are a ``Habitat``.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from map_maker.history.domain.ground import Ground
from map_maker.history.domain.settings import People
from map_maker.history.pipeline.graphs import drain_target
from map_maker.terrain.pipeline.planet_cover import LocalClimate, land_cover, smoothstep

type B = NDArray[np.bool_]
type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]

STAGE = "history.capacity"
ALGORITHM = "history-capacity-v1"

# A river's belt of irrigable ground: about ten channel widths of 7 sqrt(Q) m.
BELT_M_PER_ROOT_Q = 70.0
# Calibration of what a km² feeds (persons): 55 on arable ground (110 gave 2.8 billion
# people on the reference world), 2.5 by herding open ground, 3 by fishing a coast, 0.15
# by forage on any vegetated ground.
FARM_PER_KM2 = 55.0
HERD_PER_KM2 = 2.5
FISH_PER_KM2 = 3.0
FORAGE_PER_KM2 = 0.15
ARABLE_MOST = 0.8  # largest arable share of a place
ARABLE_SHARE = 0.55  # arable share of ideal ground
COAST_SPACINGS = 1.5  # a place this many mesh spacings from the sea fishes
TIDAL_SPACINGS = 1.2  # tidal flats lie within this many spacings of the sea...
TIDAL_HEIGHT_M = 8.0  # ...and below this height
SITE_COAST_SPACINGS = 1.2  # a town site this many spacings from the sea is on the coast
MOUTH_M3_S = 100.0  # a coastal site on a river of this discharge is at its mouth


@dataclass(frozen=True)
class Habitat:
    """What one people needs and how it moves: the prototype's ``civ.People``."""

    # Warm-season temperature (C): suitability rises from the first to the second and
    # falls from the third to the fourth.
    summer_c: tuple[float, float, float, float] = (8.0, 16.0, 27.0, 33.0)
    moisture: tuple[float, float] = (0.3, 0.75)  # effective water: rain-fed farming from, full at
    farming: float = 1.0  # yield multiplier on arable land
    herding: float = 1.0  # yield multiplier on grass and scrub
    forest_living: float = 0.0  # persons per km² a closed forest supports unfelled
    highland: float = 0.0  # 0 lowlanders, 1 at home on steep ground
    fishing: float = 1.0
    irrigation: float = 1.0  # use of dryland river belts
    growth_per_century: float = 0.7  # natural increase far below capacity
    pace: float = 1.0  # travel-time multiplier (riders under 1)
    seafaring_km: float = 200.0  # open water crossed in one hop
    forest_cost: float = 1.6  # travel-time multipliers
    marsh_cost: float = 2.5
    desert_cost: float = 1.5
    river_cost_h: float = 3.0  # hours lost crossing a 1,000 m³/s river without a bridge

    @property
    def rate(self) -> float:
        """Natural increase a year far below capacity."""
        return self.growth_per_century / 100.0


LOWLANDERS = Habitat()
"""The one people of the prototype and the reference history."""


@dataclass(frozen=True, eq=False)
class LandFields:
    """What the land offers at each mesh node, as the rules of people read it."""

    spacing_m: float  # mean spacing of the mesh's nodes
    land: B
    lake: B  # lakes that hold water; playas are dry ground
    height_m: F64  # 0 at sea
    temperature_c: F64
    summer_c: F64  # warmest-season temperature with the mosaic's spread of the treeline
    aridity: F64  # effective water over PET, with mosaic and slope
    discharge_m3_s: F64
    slope: F64  # steepest gradient to a neighbour, as level 1 draws it (m/m)
    tree: F64  # tree cover, with gallery trees along dryland rivers
    vegetated: F64
    peat: F64
    flood: F64  # floodplains and ponded flats
    tidal: F64


@dataclass(frozen=True, eq=False)
class Capacity:
    """The people a place supports, its arable share and whether people can live there."""

    k: F64  # persons per km²
    arable: F64
    habitable: B  # land without ice or lake


def link_sources(ground: Ground) -> I64:
    """The node each directed mesh link starts at."""
    mesh = ground.mesh
    return np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))


def mesh_slope(ground: Ground, height_m: F64) -> F64:
    """Steepest gradient to a neighbour (m/m) at each node."""
    mesh = ground.mesh
    rise = height_m[mesh.nbr] - height_m[link_sources(ground)]
    return np.maximum.reduceat(np.abs(rise) / mesh.length_m, mesh.ptr[:-1])


def mesh_relief(ground: Ground, height_m: F64) -> F64:
    """Relief among each node's neighbours (m): the highest rise to one less the lowest."""
    mesh = ground.mesh
    rise = height_m[mesh.nbr] - height_m[link_sources(ground)]
    starts = mesh.ptr[:-1]
    return np.maximum.reduceat(rise, starts) - np.minimum.reduceat(rise, starts)


def site_bonus(ground: Ground, fields: LandFields) -> F64:
    """How a site draws a town: by a river (from 30 to 3,000 m³/s), on a coast and at a
    river's mouth (``e5_growth.site_bonus`` of the research prototype)."""
    q = fields.discharge_m3_s
    river = smoothstep(np.log10(np.maximum(q, 1.0)), 1.5, 3.5)
    coast = (ground.coast_distance_m < SITE_COAST_SPACINGS * fields.spacing_m) & fields.land
    mouth = coast & (q > MOUTH_M3_S)
    return 1.0 + 0.3 * river + 0.2 * coast + 0.4 * mouth


def land_fields(ground: Ground, people: People) -> LandFields:
    """The fields of ``ground`` that the rules of people read."""
    mesh = ground.mesh
    climate, water = ground.climate, ground.water
    land = ground.land.astype(bool)
    z = np.where(land, ground.elevation_m, 0.0).astype(np.float64)
    q = water.discharge_m3_s.astype(np.float64)
    spacing = float(np.sqrt(float(mesh.area_m2.sum()) / mesh.size))
    slope = mesh_slope(ground, z) * ((spacing + 300.0) / 5300.0) ** 0.5
    local = LocalClimate(
        climate.temperature_c.astype(np.float64),
        climate.warm_season_c.astype(np.float64),
        climate.precipitation_mm.astype(np.float64),
        climate.potential_evapotranspiration_mm.astype(np.float64),
        climate.precipitation_warm_half_mm.astype(np.float64),
    )
    cover = land_cover(mesh.xyz, mesh.radius_m, local, slope)
    aridity, summer = cover.aridity, cover.summer
    warm_enough = smoothstep(summer, 9, 14)
    belt = np.clip(BELT_M_PER_ROOT_Q * np.sqrt(np.maximum(q, 0.0)) / spacing, 0, 1) * (
        q > people.stream_m3_s
    )
    gallery = (1 - cover.tree) * belt * warm_enough  # trees along dryland rivers
    tree = cover.tree + gallery
    vegetated = np.maximum(smoothstep(aridity, 0.04, 0.8), tree)
    # Height above the nearest drainage, at mesh scale.
    in_lake = water.lake >= 0
    stream = (q > people.stream_m3_s) | ~land | in_lake
    target = drain_target(water.receiver.astype(np.int64), stream)
    hand = np.maximum(z - z[target], 0.0)
    flat = 1 - smoothstep(slope, 0.003, 0.015)
    boggy = smoothstep(aridity, 0.9, 1.6) * (1 - smoothstep(summer, 14, 20)) * smoothstep(
        summer, 5, 8
    )
    mottle = smoothstep(0.6 * cover.patch + cover.fine, -0.1, 0.4)
    peat = flat * boggy * mottle
    low = 1 - smoothstep(hand, 2.0, 12.0)
    flood = low * flat * smoothstep(q, 50, 800) * smoothstep(summer, 6, 10) * (1 - peat)
    # Big rivers flood their plains whatever the local climate; humid flats pond rain.
    ponding = low * flat * smoothstep(aridity, 1.3, 2.2) * smoothstep(summer, 12, 18) * 0.5
    flood = np.maximum(flood, ponding * (1 - peat))
    tidal = (
        ((ground.coast_distance_m < TIDAL_SPACINGS * spacing) & (z < TIDAL_HEIGHT_M))
        * flat
        * smoothstep(summer, 6, 10)
        * 0.6
    )
    playa = np.zeros(mesh.size, dtype=bool)
    if in_lake.any():
        playa[in_lake] = water.lake_endorheic[water.lake[in_lake]] & (aridity[in_lake] < 0.3)
    for values in (tree, vegetated, peat, flood, tidal):
        values[~land] = 0.0
    return LandFields(
        spacing_m=spacing, land=land, lake=in_lake & ~playa, height_m=z,
        temperature_c=local.temperature_c, summer_c=summer, aridity=aridity, discharge_m3_s=q,
        slope=slope, tree=tree, vegetated=vegetated, peat=peat, flood=flood, tidal=tidal,
    )


def capacity(ground: Ground, fields: LandFields, habitat: Habitat, people: People) -> Capacity:
    """Persons per km² the land supports at the baseline technology, and its arable share."""
    land = fields.land & (ground.climate.ice_m <= 1.0) & ~fields.lake
    summer, t, aridity = fields.summer_c, fields.temperature_c, fields.aridity
    a, b, e, f = habitat.summer_c
    s_t = smoothstep(summer, a, b) * (1 - 0.5 * smoothstep(t, e, f))
    lo, hi = habitat.moisture
    s_m = smoothstep(aridity, lo, hi) * (1 - 0.3 * smoothstep(aridity, 2.5, 4.0))
    q = fields.discharge_m3_s
    belt = np.clip(BELT_M_PER_ROOT_Q * np.sqrt(np.maximum(q, 0.0)) / fields.spacing_m, 0, 1) * (
        q > people.stream_m3_s
    )
    irrigated = habitat.irrigation * (1 - s_m) * np.clip(6 * belt, 0, 1)
    steep = smoothstep(fields.slope, 0.04, 0.25)
    s_s = 1 - steep * (1 - 0.6 * habitat.highland)
    wet = np.clip(fields.peat + 0.6 * fields.flood + fields.tidal, 0, 1)
    zeros = np.zeros(ground.size)
    depth = zeros if ground.basin_depth_m is None else ground.basin_depth_m.astype(np.float64)
    trap = zeros if ground.flood_basalt is None else ground.flood_basalt.astype(np.float64)
    basin = smoothstep(depth, 50, 800)
    basalt = np.clip(trap, 0, 1)
    soil = 1 + 0.25 * basin + 0.15 * basalt
    arable = np.clip(
        ARABLE_SHARE * s_t * np.maximum(s_m, irrigated) * s_s * (1 - wet) * soil, 0, ARABLE_MOST
    )
    warm_yield = 0.6 + 0.4 * smoothstep(t, 8, 22)
    farm = habitat.farming * arable * FARM_PER_KM2 * warm_yield
    open_ground = fields.vegetated * (1 - 0.7 * fields.tree)
    herd = habitat.herding * (1 - arable) * open_ground * HERD_PER_KM2 * smoothstep(summer, 5, 10)
    coast = (ground.coast_distance_m < COAST_SPACINGS * fields.spacing_m) & land
    fish = habitat.fishing * FISH_PER_KM2 * coast * smoothstep(summer, 5, 10)
    wood = habitat.forest_living * fields.tree * smoothstep(summer, 8, 14)
    forage = FORAGE_PER_KM2 * fields.vegetated
    k = np.where(land, farm + herd + fish + wood + forage, 0.0)
    return Capacity(k=k, arable=np.where(land, arable, 0.0), habitable=land)
