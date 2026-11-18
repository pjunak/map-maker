# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Land cover: tree, grass, bare ground and wetland at world positions (ADR-0168).

Cover is a pure function of what a level knows at a position: the planet's climate
there, lapse-corrected to the height the level draws, the level's slope (scaled to
level 1, ADR-0105) and terrain position, and the share of the ground in river belts.
Its mosaic noise is fixed to the world. So a position has the same cover in every
window of a level, and each level draws its cover on its own relief.

* **Water.** Effective water is growing-season-weighted precipitation over PET,
  varied by a mosaic of soils and groundwater, wetter in valleys and drier on ridges
  and steep slopes. River belts water dry ground.
* **Warmth.** Trees need warm summers: the treeline is a mosaic near the 10 °C
  warmest-month isotherm, reaching further in sheltered valleys and along rivers.
  Plant cover thins towards the polar deserts (Walker et al. 2005).
* **Wetland.** Bogs and fens on flat, low, cool and humid ground.

Classes are derived from the fields and the climate; they are never an input.
Clearance by people and soils are not modelled.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.pipeline.planet_detail import eroded_fbm

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type I8 = NDArray[np.int8]

PATCH_M = 300e3  # coarsest mosaic of soils and groundwater
PATCH_SEED = 41
FINE_SEED = 53
FINE_MOSAIC_M = 35e3  # finest mosaic on the planet's maps; finer levels pass their own
# Moisture shift (in log effective water) between ridge crests and valley floors.
TERRAIN_MOISTURE = 0.5
# Local spread of the effective summer warmth that places treeline and tundra (C).
ECOTONE_C = 3.0
# A river keeps groundwater near the surface across its belt, the floodplain its bends
# sweep: about one meander wavelength, which regional maps draw 11 bankfull widths of
# 4.8 m per sqrt(m^3/s) long.
RIVER_BELT_M_PER_ROOT_Q = 53.0
# In drylands ground within a belt has up to 1 + RIVER_WATER times the effective water
# (the share of a belt in a map's pixel scales it)...
RIVER_WATER = 9.0
# ...and trees reach this much (C) further up and poleward along rivers.
RIVER_WARMTH_C = 2.4
# Vascular plants cover under 5 % of the ground where the warmest month averages 0-3 C, 5-25 %
# at 3-5 C, 5-50 % at 5-7 C, 50-80 % at 7-9 C and 80-100 % at 9-12 C (the bioclimate
# subzones of the Circumpolar Arctic Vegetation Map, Walker et al. 2005). Plant cover
# rises smoothly between these warmths; the middle of every subzone falls in its range.
PLANT_WARMTH_C = (2.0, 11.0)


@dataclass(frozen=True, slots=True)
class LocalClimate:
    """The planet's climate at world positions, lapse-corrected to the height drawn there.

    The climate's half-years average to its annual values: the coldest month lies as
    far below the annual mean as the warmest lies above it, and the cold half-year's
    precipitation rate is twice the annual less the warm half-year's.
    """

    temperature_c: F64
    warm_season_c: F64
    precipitation_mm: F64
    pet_mm: F64
    # Warm-half-year rate (mm/yr): vegetation follows growing-season water, so
    # summer-dry Mediterranean land browns and summer-wet monsoon land greens.
    growing_mm: F64 | None = None

    @property
    def cold_season_c(self) -> F64:
        return 2 * self.temperature_c - self.warm_season_c

    @property
    def warm_half_mm(self) -> F64:
        return self.precipitation_mm if self.growing_mm is None else self.growing_mm

    @property
    def cold_half_mm(self) -> F64:
        return np.maximum(2 * self.precipitation_mm - self.warm_half_mm, 0.0)


@dataclass(frozen=True, slots=True)
class LandCover:
    """Cover of the ground at each position; ``tree + grass + bare`` is 1."""

    tree: F64  # tree canopy
    grass: F64  # grass, shrubs and tundra plants
    bare: F64  # sand, stone, rock and polar desert
    wetland: F64  # bog and fen, standing on any of the above
    dry: F64  # share of the ground left bare for want of water
    summer: F64  # effective warmest-month temperature that places trees and tundra (C)
    aridity: F64  # effective water: growing-season water over PET, with mosaic and terrain
    patch: F64  # the mosaic noise (PATCH_M), about 0 +- 0.5
    fine: F64  # the finest mosaic noise

    @property
    def vegetated(self) -> F64:
        return self.tree + self.grass


def smoothstep(x: F64, a: float, b: float) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def river_belt_m(discharge_m3_s: F64) -> F64:
    """Width (m) of the belt of a river carrying ``discharge_m3_s``."""
    return RIVER_BELT_M_PER_ROOT_Q * np.sqrt(np.maximum(discharge_m3_s, 0.0))


def land_cover(
    points: F64,
    radius_m: float,
    climate: LocalClimate,
    slope: F64,
    position: F64 | None = None,
    river: F64 | None = None,
    mosaic_m: float = FINE_MOSAIC_M,
    slope_scale: float = 1.0,
) -> LandCover:
    """Cover at ``points`` (unit vectors, one per value of ``slope``) on a planet of ``radius_m``.

    ``slope`` (m/m) is as level 1 would draw it; ``slope_scale`` is how much steeper
    the map's own flats are (wetlands need flat ground). ``position`` runs from -1 on
    valley floors to +1 on ridge crests; ``river`` is the share of the ground within
    river belts (``river_belt_m``), whose cover is mixed in at that share, so a pixel
    holds as much river ground as the belts cover at any pixel size. ``mosaic_m`` is
    the finest mosaic the level draws.
    """
    shape = slope.shape
    zeros = np.zeros(len(points))
    patch = eroded_fbm(points, zeros, PATCH_SEED, 5, radius_m / PATCH_M, 0.55, 0.0).reshape(shape)
    fine = eroded_fbm(points, zeros, FINE_SEED, 4, radius_m / mosaic_m, 0.55, 0.0).reshape(shape)
    terrain = -0.8 * smoothstep(slope, 0.1, 0.5)
    if position is not None:
        terrain = terrain - TERRAIN_MOISTURE * position
    water = 0.45 * climate.precipitation_mm + 0.55 * climate.warm_half_mm
    aridity = water / np.maximum(climate.pet_mm, 1.0) * np.exp(0.45 * patch + 0.3 * fine + terrain)
    # The polar treeline is no line of latitude: forest-tundra is a mosaic 100-300 km
    # wide, forest reaches poleward in sheltered valleys and along rivers (Mackenzie,
    # Lena) and gives way early on exposed uplands.
    sheltered = 0.0 if position is None else -1.2 * position
    summer = climate.warm_season_c + ECOTONE_C * (0.7 * patch + 0.5 * fine) + sheltered
    # Flat, cool, humid lowlands drain badly into bogs and fens (West Siberian Plain,
    # Hudson Bay Lowlands).
    flat = 1 - smoothstep(slope, 0.003 * slope_scale, 0.015 * slope_scale)
    low_ground = 1.0 if position is None else smoothstep(-position, -0.3, 0.4)
    mottle = smoothstep(0.6 * patch + fine, -0.1, 0.4)
    boggy_ground = flat * low_ground * mottle
    watered, vegetated, tree, wetland = _ground(aridity, summer, boggy_ground)
    if river is not None:
        # Only drylands show river corridors; humid land is green either way.
        wet = aridity * (1 + RIVER_WATER * (1 - smoothstep(aridity, 0.25, 0.9)))
        near = _ground(wet, summer + RIVER_WARMTH_C, boggy_ground)
        watered, vegetated, tree, wetland = (
            (1 - river) * away + river * within
            for away, within in zip((watered, vegetated, tree, wetland), near, strict=True)
        )
        aridity = (1 - river) * aridity + river * wet
        summer = summer + RIVER_WARMTH_C * river
    return LandCover(
        tree,
        np.maximum(vegetated - tree, 0.0),
        1 - vegetated,
        wetland,
        1 - watered,
        summer,
        aridity,
        patch,
        fine,
    )


def _ground(aridity: F64, summer: F64, boggy_ground: F64) -> tuple[F64, F64, F64, F64]:
    """Watered, vegetated, tree and wetland shares of ground with this water and warmth."""
    watered = smoothstep(aridity, 0.04, 0.8)
    vegetated = watered * smoothstep(summer, *PLANT_WARMTH_C)
    tree = smoothstep(aridity, 0.6, 1.25) * smoothstep(summer, 9, 14)
    cool = (1 - smoothstep(summer, 14, 20)) * smoothstep(summer, 5, 8)
    return watered, vegetated, tree, boggy_ground * smoothstep(aridity, 0.9, 1.6) * cool


COVER_CLASSES = (
    "none",
    "ice",
    "polar barren",
    "tundra",
    "alpine",
    "taiga",
    "boreal woodland",
    "cold steppe",
    "cold desert",
    "temperate rainforest",
    "temperate broadleaf forest",
    "cold-temperate mixed forest",
    "mediterranean woodland and scrub",
    "forest-steppe and open woodland",
    "steppe",
    "shrub semi-desert",
    "desert",
    "tropical rainforest",
    "tropical seasonal forest",
    "savanna",
    "dry grassland and thorn scrub",
    "xeric shrubland",
)
COVER_GROUPS: dict[str, tuple[str, ...]] = {
    "closed forest": (
        "taiga", "temperate rainforest", "temperate broadleaf forest",
        "cold-temperate mixed forest", "tropical rainforest", "tropical seasonal forest",
    ),
    "open woodland, savanna and scrub": (
        "boreal woodland", "mediterranean woodland and scrub", "forest-steppe and open woodland",
        "savanna",
    ),
    "grassland and steppe": ("cold steppe", "steppe", "dry grassland and thorn scrub"),
    "desert and semi-desert": ("cold desert", "shrub semi-desert", "desert", "xeric shrubland"),
    "tundra, alpine and polar barren": ("tundra", "alpine", "polar barren"),
    "ice": ("ice",),
}
CLOSED_TREES = 0.5  # tree cover of closed forest
OPEN_TREES = 0.15  # of open woodland and savanna
GRASSED = 0.4  # plant cover of grassland and steppe
SHRUBBED = 0.12  # of shrub semi-desert
ALPINE_M = 1200.0  # cold ground above this that would be warm at sea level is alpine
ALPINE_SEA_LEVEL_C = 12.0


def cover_classes(
    cover: LandCover,
    climate: LocalClimate,
    land: B,
    ice: B,
    height_m: F64,
    lapse_c_per_km: float,
) -> I8:
    """Index into COVER_CLASSES at each position (0 off ``land``).

    Tree and plant cover pick the class within thermal zones: cold (summer below
    10 °C), boreal (annual mean below 3 °C), temperate and tropical (18 °C and
    above). Ice is ``ice`` (ice sheets) or ground whose warmest month is below 0 °C.
    """
    summer = cover.summer
    t, warm = climate.temperature_c, climate.warm_season_c
    tree, plants = cover.tree, cover.vegetated
    cold = summer < 10
    boreal = ~cold & (t < 3)
    temperate = ~cold & ~boreal & (t < 18)
    tropical = ~cold & (t >= 18)
    summer_dry = (climate.warm_half_mm < 0.45 * climate.cold_half_mm) & (warm > 17)
    dry_rate = np.minimum(climate.warm_half_mm, climate.cold_half_mm)
    sea_level_summer = warm + lapse_c_per_km * height_m / 1000
    index = {name: k for k, name in enumerate(COVER_CLASSES)}
    out = np.zeros(summer.shape, dtype=np.int8)
    open_ground = land.copy()

    def put(where: B, name: str) -> None:
        chosen = where & open_ground
        out[chosen] = index[name]
        open_ground[chosen] = False

    put(ice | (warm < 0), "ice")
    put(cold & (summer < 4), "polar barren")
    put(cold & (sea_level_summer >= ALPINE_SEA_LEVEL_C) & (height_m > ALPINE_M), "alpine")
    put(cold, "tundra")
    put(boreal & (tree >= CLOSED_TREES), "taiga")
    put(boreal & (tree >= OPEN_TREES), "boreal woodland")
    put(boreal & (plants >= GRASSED), "cold steppe")
    put(boreal, "cold desert")
    forest = temperate & (tree >= CLOSED_TREES)
    put(forest & (cover.aridity >= 2.0) & (climate.cold_season_c > 0), "temperate rainforest")
    put(forest & summer_dry, "mediterranean woodland and scrub")
    put(forest & (climate.cold_season_c < -3), "cold-temperate mixed forest")
    put(forest, "temperate broadleaf forest")
    woodland = temperate & (tree >= OPEN_TREES)
    put(woodland & summer_dry, "mediterranean woodland and scrub")
    put(woodland, "forest-steppe and open woodland")
    put(temperate & (plants >= GRASSED), "steppe")
    put(temperate & (plants >= SHRUBBED), "shrub semi-desert")
    put(temperate & (t < 8), "cold desert")
    put(temperate, "desert")
    put(tropical & (tree >= 0.6) & (dry_rate >= 700), "tropical rainforest")
    put(tropical & (tree >= CLOSED_TREES), "tropical seasonal forest")
    put(tropical & (tree >= OPEN_TREES), "savanna")
    put(tropical & (plants >= GRASSED), "dry grassland and thorn scrub")
    put(tropical & (plants >= SHRUBBED), "xeric shrubland")
    put(tropical, "desert")
    return out
