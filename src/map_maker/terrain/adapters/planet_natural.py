# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Natural-colour cartography for planet rasters (derived display, not authority).

The look follows natural-colour shaded-relief atlases rather than discrete
biome fills:

* **Display relief.** The triangle-interpolated planet surface plus sub-mesh
  eroded detail, scaled by local relief, faded at coasts and suppressed along
  large rivers.
* **Shading.** Multi-directional hillshade on that display relief.
* **Land colour.** Continuous colour from per-pixel climate:
  - aridity P/PET with soil patchiness sets desert, steppe, grass or forest;
  - temperature, lapse-corrected to the pixel's height, picks tropical,
    temperate or boreal forest, tundra and perennial snow;
  - slope exposes rock, and bare dryland hills read dark brown;
  - ice sheets (ADR-0093) show firn above their equilibrium line and bare blue
    ice below it, on a smooth surface where it rises above the detailed relief.
* **Ocean colour.** Depth-tinted, with subtly shaded abyssal texture.
* **Rivers.** Tapered with discharge, smoothed and anti-aliased.
"""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, cast

import numpy as np
from numpy.typing import NDArray
from PIL import Image, ImageDraw
from scipy.interpolate import CubicHermiteSpline
from scipy.ndimage import distance_transform_edt, gaussian_filter, gaussian_filter1d
from scipy.spatial import KDTree
from scipy.special import jv, ndtr

from map_maker.terrain.adapters.map_parchment import ParchmentInputs, parchment_image
from map_maker.terrain.adapters.planet_render import (
    FrameRaster,
    PlanetRasters,
    ice_covered,
    river_threshold_m3_s,
)
from map_maker.terrain.pipeline.planet import PlanetResult
from map_maker.terrain.pipeline.planet_detail import carve_valleys, eroded_fbm
from map_maker.terrain.pipeline.planet_ice import (
    equilibrium_line_c,
    ice_sheet_nodes,
    margin_distance,
    nye_thickness,
    sample_ice,
)
from map_maker.terrain.pipeline.planet_noise import value_noise3
from map_maker.terrain.pipeline.planet_volcanism import GUYOT_DEPTH_M, SEAMOUNT, edifice_height
from map_maker.terrain.pipeline.planet_wonders import WonderCover, wonder_cover, wonder_relief

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type RGB = tuple[int, int, int]

DETAIL_SEED = 7
DETAIL_WAVELENGTH_M = 110e3
DETAIL_OCTAVES = 8
SEA_TEXTURE_M = 180.0
EXAGGERATION = 13.0
EDIFICE_SHADE = 0.5  # share of volcano height that hillshade sees (see display_fields)
CARVE_ERODIBILITY = 0.3  # K * dt for display valley carving (m^0)
CARVE_STEPS = 4
# (radius m, weight, height scale m) of the multi-scale openness term.
OPENNESS_SCALES = ((8e3, 0.4, 120.0), (30e3, 0.35, 350.0), (120e3, 0.25, 800.0))
OPENNESS_GAIN = 0.3
# Moisture shift (in log aridity) between ridge crests and valley floors.
TERRAIN_MOISTURE = 0.5
# The ice surface is smoothed over this share of the mesh spacing, which hides
# the facets of triangle-linear interpolation.
ICE_SMOOTHING_SPACINGS = 0.6
# Ice surfaces undulate by tens of metres over kilometres where flow crosses
# bed relief, and by metres over hundreds of metres (dunes, sastrugi fields);
# the undulations give the domes texture in hillshade at every scale.
ICE_UNDULATION_M = 50.0  # amplitude of the coarsest octave
ICE_UNDULATION_WAVELENGTH_M = 40e3
ICE_UNDULATION_FINEST_M = 400.0
ICE_UNDULATION_SEED = 31
# Polar sun stands low, so ice relief reads strongly in imagery: gentle ice
# slopes get this much more hillshade contrast than land, saturating at
# ICE_SHADE_LIMIT so steep ice fronts do not turn black.
ICE_SHADE_GAIN = 2.5
ICE_SHADE_LIMIT = 0.5

DESERT_HOT: RGB = (208, 186, 146)
DESERT_COLD: RGB = (176, 166, 140)
DESERT_OCHRE: RGB = (186, 146, 106)
DESERT_GREY: RGB = (150, 136, 118)
ERG_HOT: RGB = (226, 178, 114)
ERG_COLD: RGB = (214, 190, 146)
REG: RGB = (156, 132, 106)
STEPPE: RGB = (160, 152, 104)
GRASS_WARM: RGB = (128, 140, 80)
GRASS_COOL: RGB = (118, 136, 88)
FOREST_TROPICAL: RGB = (46, 82, 42)
FOREST_TEMPERATE: RGB = (68, 98, 56)
FOREST_BOREAL: RGB = (58, 78, 60)
TUNDRA: RGB = (150, 146, 124)
# Local spread of the effective summer warmth that places treeline and tundra (C).
ECOTONE_C = 3.0
WETLAND: RGB = (92, 98, 70)
ROCK: RGB = (132, 122, 112)
BARE_DRYLAND: RGB = (124, 102, 80)
SNOW: RGB = (242, 244, 247)
BARE_ICE: RGB = (176, 196, 210)  # ablation-zone glacier ice, bluish grey
VOLCANIC_ROCK: RGB = (82, 74, 70)
BASALT_SOIL: RGB = (96, 86, 72)
FRESH_LAVA: RGB = (34, 31, 30)
ASH: RGB = (138, 132, 124)
LAVA_GLOW: RGB = (246, 104, 32)
SPRAY: RGB = (236, 243, 247)
# A river falls where the ground under it is this steep at the map's pixel size.
ATLAS_FALLS_SLOPE = 0.2
REGION_FALLS_SLOPE = 0.35
OASIS_GREEN: RGB = (58, 108, 46)
LAKE: RGB = (62, 106, 146)
# Closed lakes are saline: shallow, paler and greener than fresh water.
SALINE_LAKE: RGB = (74, 128, 142)
# A playa's lowest middle is white salt crust; towards its shores lie clay pan and
# damp mud, mottled at every scale (Bonneville, Badwater, Etosha).
PLAYA_CRUST: RGB = (232, 229, 218)
PLAYA_CLAY: RGB = (198, 188, 166)
PLAYA_DAMP: RGB = (166, 158, 140)
PLAYA_CRUST_M = 3e3  # the crust whitens over this distance in from the shore
PLAYA_MOTTLE_M = 8e3  # coarsest mottle of crust, clay and moisture; finer maps add octaves
PLAYA_SHORE_M = 60.0  # a playa's shore grades into the ground around it over about this
PLAYA_SEED = 89
RIVER: RGB = (62, 104, 150)
# Rivers that stop flowing a month or more a year: over Earth's rivers (GIRES,
# Messager et al. 2021) half the length of a size is that dry where its basin runs off
# less than this; big rivers fed by wetter headwaters flow at far lower basin runoff.
# Rows: (upstream area km^2, runoff mm/yr), half-decade classes, log-interpolated.
INTERMITTENT_RUNOFF = (
    (18.0, 249.0), (56.0, 230.0), (178.0, 214.0), (562.0, 192.0), (1_778.0, 156.0),
    (5_623.0, 106.0), (17_783.0, 68.0), (56_234.0, 51.0), (177_828.0, 21.0), (562_341.0, 8.5),
)
INTERMITTENT_SHOWN = 0.6  # intermittent rivers are inked at this share of a river's
INTERMITTENT_DASH_PX = (6.0, 4.0)  # their dashes, drawn and left out, in pixels
SECONDS_PER_YEAR = 365.25 * 86400
SEA_STOPS: tuple[tuple[float, RGB], ...] = (
    (0, (62, 110, 144)),
    (60, (55, 101, 137)),
    (160, (47, 91, 129)),
    (1000, (35, 73, 113)),
    (2500, (27, 59, 99)),
    (4500, (19, 44, 82)),
    (7000, (12, 30, 62)),
)
HYPSOMETRIC: tuple[tuple[float, RGB], ...] = (
    (0, (104, 136, 92)),
    (300, (138, 156, 106)),
    (800, (178, 172, 128)),
    (1500, (176, 150, 112)),
    (2500, (150, 128, 106)),
    (3500, (164, 156, 150)),
    (5000, (236, 236, 236)),
)


def _smooth(x: F64, a: float, b: float) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def smoothstep_array(x: F64, a: float, b: float) -> F64:
    return _smooth(x, a, b)


def _mix(base: F64, colour: RGB | F64, weight: F64) -> F64:
    target = np.asarray(colour, dtype=np.float64)
    return base * (1 - weight)[..., None] + target * weight[..., None]


def ramp(z: F64, stops: tuple[tuple[float, RGB], ...]) -> F64:
    xs = np.array([s[0] for s in stops], dtype=np.float64)
    return np.stack([np.interp(z, xs, [s[1][k] for s in stops]) for k in range(3)], axis=-1)


@dataclass(frozen=True, slots=True)
class IcePixels:
    """Ice sheets at each pixel (ADR-0093)."""

    cover: F64  # 0..1, anti-aliased
    balance_m: F64  # surface mass balance (m of ice a year): firn above 0, bare ice below

    @property
    def covered(self) -> B:
        return self.cover > 0.5


@dataclass(frozen=True)
class DisplayFields:
    """Per-pixel fields shared by the natural and relief maps."""

    elevation_m: F64  # display relief: land with detail, sea with texture
    base_m: F64  # surface the climate fields refer to (no detail, no volcanoes)
    slope: F64  # display slope (m/m)
    light: F64  # multi-directional hillshade, 1.0 on flat ground
    position: F64  # -1 (valley floor) .. +1 (ridge crest), multi-scale openness
    volcanic: F64  # 0..1 cover of young volcanic edifices
    ice: IcePixels


def ice_surface(
    margin_m: F64,
    thickness_m: F64,
    bed_m: F64,
    smooth: Callable[[F64], F64],
    undulation: F64,
) -> tuple[B, F64]:
    """Where ice lies inside its margin, and its surface (m).

    The ice rests on the mesh-scale bed ``bed_m``; ``smooth`` removes the
    facets of interpolation. Near the margin, thickness follows Nye's profile.
    Maps draw ice where this surface lies above their detailed relief, so thin
    ice near the margin fills valleys and leaves ridges bare, and nunataks rise
    through thicker ice.
    """
    thickness = np.minimum(smooth(thickness_m), nye_thickness(margin_m))
    surface = smooth(bed_m) + thickness + undulation * _smooth(thickness, 0.0, 300.0)
    return (margin_m > 0) & (thickness > 0), surface


def ice_undulation(points: F64, radius_m: float, finest_m: float) -> F64:
    """Surface undulation (m) of ice sheets down to ``finest_m``, anchored to the world.

    Finer maps add octaves; coarser octaves keep their height.
    """
    octaves = max(1, min(8, 1 + int(np.log(ICE_UNDULATION_WAVELENGTH_M / finest_m) / np.log(2.03))))
    gain = 0.5
    waves = eroded_fbm(
        points, np.zeros(len(points)), ICE_UNDULATION_SEED, octaves,
        radius_m / ICE_UNDULATION_WAVELENGTH_M, gain, 0.0,
    )
    return ICE_UNDULATION_M * waves * sum(gain**k for k in range(octaves))


def display_fields(
    result: PlanetResult,
    raster: FrameRaster,
    land_px: B,
    base_land: F64,
    base_sea: F64,
    islands_px: B | None = None,
) -> DisplayFields:
    mesh = result.mesh
    radius = mesh.radius_m
    shape = raster.shape
    points = raster.queries
    coast = raster.interpolate(
        mesh, np.maximum(np.where(np.isfinite(result.coast_m), result.coast_m, 0), 0)
    )
    discharge = raster.interpolate(mesh, np.log1p(np.maximum(result.lakes.discharge_m3_s, 0.0)))
    # The mesh carries volcanoes widened to its resolution; redraw them sharply.
    sharp = edifice_height(points, radius, result.volcanoes).reshape(shape)
    coarse = raster.interpolate(mesh, result.volcanic_m)
    islands = np.zeros(shape, dtype=bool) if islands_px is None else islands_px
    # Island pixels already carry their sharp volcano surface.
    base_land = np.where(land_px & ~islands, base_land - coarse + sharp, base_land)
    # Craters and chasms too are redrawn at pixel scale.
    cut = wonder_relief(points, radius, result.wonders, 2 * np.pi * radius / shape[1])
    cut = cut.reshape(shape)
    base_land = np.where(
        land_px & ~islands, base_land - raster.interpolate(mesh, result.wonder_m) + cut, base_land
    )
    sea_floor = base_sea - coarse
    base_sea = np.where(
        land_px, base_sea, np.minimum(sea_floor + sharp, np.maximum(sea_floor, GUYOT_DEPTH_M))
    )
    # Edifice relief drawn at pixel scale, on land and on the sea floor.
    edifice = np.where(land_px, sharp, base_sea - sea_floor)
    # Fresh lava and ash show near summits; lower flanks weather like their surroundings.
    # An island's cone rises from the sea floor, so its summit share is its height
    # above the sea: measured from the floor, a whole island read as fresh lava.
    volcanic = np.where(land_px, _smooth(np.where(islands, base_land, sharp), 300.0, 2500.0), 0.0)
    ridged = _smooth(base_land, 500, 2200).ravel()
    detail = eroded_fbm(
        points, ridged, DETAIL_SEED, DETAIL_OCTAVES, radius / DETAIL_WAVELENGTH_M, 0.55, 0.12
    ).reshape(shape) - 0.17 * ridged.reshape(shape)
    rows, columns = shape
    dy = np.pi * radius / rows
    dx = 2 * np.pi * radius / columns * np.maximum(np.cos(raster.latitude), 0.05)[:, None]
    # Detail follows the mesh-scale relief: flat alluvial plains and plateau tops
    # stay smooth, as they look on Earth, while slopes get ridges and gullies.
    base_slope = np.hypot(
        np.gradient(base_land, axis=0) / dy,
        (np.roll(base_land, -1, 1) - np.roll(base_land, 1, 1)) / (2 * dx),
    )
    ruggedness = 0.2 + 0.8 * _smooth(gaussian_filter(base_slope, 2.0), 0.001, 0.012)
    amplitude = (
        (45 + 0.38 * base_land)
        * ruggedness
        * (1 - 0.6 * volcanic)  # young cones have smooth, little-dissected flanks
        # Detail fades at the coast; volcanic islands lie off the authored coast,
        # so theirs fades over their lowest few hundred metres instead.
        * np.where(islands, _smooth(base_land, 0.0, 400.0), _smooth(coast, 0, 25e3))
        / (1 + np.sqrt(np.expm1(discharge)) / 12)
    )
    rough = np.where(land_px, base_land + amplitude * detail, 0.0)
    land = np.maximum(
        base_land + amplitude * detail - valley_depth(rough, raster, land_px, amplitude), 1.0
    )
    covered = np.zeros(shape, dtype=bool)
    balance = np.zeros(shape)
    sheets = ice_sheet_nodes(
        mesh, result.ice.thickness_m, np.where(result.land, result.lakes.surface_m, 0.0)
    )
    if sheets.any():
        margin, thickness, balance = (
            v.reshape(shape)
            for v in sample_ice(
                mesh, result.ice, margin_distance(mesh, sheets), points,
                6 * np.pi * radius / columns, result.settings.seed,
            )
        )
        bed = raster.interpolate(mesh, np.where(result.land, np.maximum(result.elevation_m, 0), 0))

        def smooth(values: F64) -> F64:
            return blur_m(values, ICE_SMOOTHING_SPACINGS * mesh.spacing_m, dy, dx[:, 0])

        pixel_m = 2 * np.pi * radius / columns
        waves = ice_undulation(points, radius, max(2 * pixel_m, ICE_UNDULATION_FINEST_M))
        on_ice, surface = ice_surface(margin, thickness, bed, smooth, waves.reshape(shape))
        covered = on_ice & land_px & (surface > land)
        land = np.where(covered, surface, land)
    hills = eroded_fbm(
        points, np.zeros(len(points)), DETAIL_SEED + 4, 5, radius / 60e3, 0.55, 0.0
    ).reshape(shape)
    sea = base_sea + _smooth(-base_sea, 500, 3000) * SEA_TEXTURE_M * hills
    z = np.where(land_px, land, np.minimum(sea, -1.0))
    gy = np.gradient(z, axis=0) / dy
    gx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) / (2 * dx)
    slope = np.hypot(gx, gy)
    # The exaggeration brings out relief the mesh smooths away. Volcanoes are
    # drawn at pixel scale with their slopes resolved, so at full exaggeration
    # they shade as glossy marbles: they are lit with EDIFICE_SHADE of their
    # height (none where an ice sheet buries them).
    lit = z - (1 - EDIFICE_SHADE) * np.where(covered, 0.0, edifice)
    _, light = shading(
        (np.roll(lit, -1, 1) - np.roll(lit, 1, 1)) / (2 * dx), np.gradient(lit, axis=0) / dy,
        EXAGGERATION,
    )
    position = openness(z, dy, dx[:, 0])
    light = light * (1 + OPENNESS_GAIN * position)
    # The surface the climate fields refer to: mesh land without its volcanoes
    # (they rise after the climate is simulated, so whole edifices are
    # lapse-corrected), or a volcanic island's coarse mesh height (its
    # temperatures are lapse-corrected to that height).
    base = np.where(
        islands,
        raster.interpolate(mesh, np.where(result.islands, result.elevation_m, 0.0)),
        base_land - sharp - cut,
    )
    ice = IcePixels(gaussian_filter(covered.astype(np.float64), 0.6), balance)
    return DisplayFields(z, base, slope, light, position, volcanic, ice)


def openness(z: F64, dy_m: float, dx_m: F64) -> F64:
    """Height above the local mean at several radii, squashed to -1..1.

    A cheap stand-in for texture shading (Brown 2010) and sky-view factor
    (Zakšek et al. 2011): ridges brighten and valleys darken at every scale, so
    the relief hierarchy reads even where the hillshade light runs along a ridge.
    ``dx_m`` is the east-west pixel width of each row; columns wrap around.
    """
    total = np.zeros_like(z)
    for radius_m, weight, scale_m in OPENNESS_SCALES:
        total += weight * np.tanh((z - blur_m(z, radius_m, dy_m, dx_m)) / scale_m)
    return total


def blur_m(z: F64, sigma_m: float, dy_m: float, dx_m: F64) -> F64:
    """Gaussian blur of a world-frame raster with ``sigma_m`` metres on the ground.

    ``dx_m`` is the east-west pixel width of each row; columns wrap around.
    """
    blurred = gaussian_filter1d(z, sigma_m / dy_m, axis=0, mode="nearest")
    # Rows share a latitude-dependent east-west sigma; blur bands of rows with
    # similar sigma together.
    sigma = np.minimum(sigma_m / dx_m, z.shape[1] / 4)
    bands = np.round(np.log(sigma) * 8).astype(np.int64)
    for band in np.unique(bands):
        rows = bands == band
        blurred[rows] = gaussian_filter1d(
            blurred[rows], float(np.median(sigma[rows])), axis=1, mode="wrap"
        )
    return blurred


def valley_depth(rough: F64, raster: FrameRaster, land_px: B, amplitude: F64) -> F64:
    """Display-only valley incision below the mesh scale (see ``carve_valleys``).

    Stream power routed over the textured surface turns its hollows into
    branching valleys, so relief reads at Earth-like scale instead of as broad
    smooth ramps between mesh-scale rivers. Incision is capped at the local
    detail amplitude and faded on flats, which would carve grid-aligned grooves.
    """
    rows, columns = raster.shape
    radius = raster.frame.radius_km * 1000
    dy = np.pi * radius / rows
    dx = 2 * np.pi * radius / columns * np.maximum(np.cos(raster.latitude), 0.05)
    carved = carve_valleys(rough, ~land_px, dy, dx, CARVE_ERODIBILITY, 0.5, CARVE_STEPS, wrap=True)
    gy = np.gradient(rough, axis=0) / dy
    gx = np.gradient(rough, axis=1) / dx[:, None]
    steep = np.clip((gaussian_filter(np.hypot(gx, gy), 2.0) - 0.002) / 0.01, 0, 1)
    depth = np.clip(rough - carved, 0, amplitude) * steep
    return gaussian_filter(depth, (1.0, 1.0), mode=cast(Any, ("nearest", "wrap")))


def shading(gx: F64, gy: F64, exaggeration: float) -> tuple[F64, F64]:
    """Slope (m/m) and multi-directional hillshade normalised to 1 on flat ground.

    ``gx`` is the eastward and ``gy`` the southward (image-row) height gradient.
    """

    def shade(azimuth: float, altitude: float) -> F64:
        az, alt = np.deg2rad(azimuth), np.deg2rad(altitude)
        lx, ly, lz = np.cos(alt) * np.sin(az), np.cos(alt) * np.cos(az), np.sin(alt)
        sx, sy = gx * exaggeration, gy * exaggeration
        return (-sx * lx + sy * ly + lz) / np.sqrt(sx * sx + sy * sy + 1)

    combined = 0.62 * shade(315, 42) + 0.23 * shade(270, 50) + 0.15 * shade(355, 55)
    flat = (
        0.62 * np.sin(np.deg2rad(42))
        + 0.23 * np.sin(np.deg2rad(50))
        + 0.15 * np.sin(np.deg2rad(55))
    )
    return np.hypot(gx, gy), np.clip(combined, 0, None) / flat


@dataclass(frozen=True)
class PixelClimate:
    """Climate at each pixel, already lapse-corrected to the displayed height."""

    temperature_c: F64
    warm_season_c: F64
    precipitation_mm: F64
    pet_mm: F64
    # Warm-half-year rate (mm/yr): vegetation follows growing-season water, so
    # summer-dry Mediterranean land browns and summer-wet monsoon land greens.
    growing_mm: F64 | None = None


@dataclass(frozen=True, slots=True)
class Vegetation:
    """Land-cover fields shared by the atlas and symbol maps (per pixel)."""

    patch: F64  # ~300 km mosaic noise
    fine: F64  # finest mosaic noise
    aridity: F64  # effective water / PET with mosaic and terrain
    veg: F64  # 0 bare .. 1 closed vegetation
    summer: F64  # effective warm-season temperature for treeline and tundra (C)
    forest: F64  # 0..1 tree cover
    wetland: F64  # 0..1 bog and fen cover


def vegetation(
    points: F64,
    radius_m: float,
    climate: PixelClimate,
    slope: F64,
    position: F64 | None = None,
    wet: F64 | None = None,
    fine_wavelength_m: float = 35e3,
    slope_scale: float = 1.0,
) -> Vegetation:
    """Vegetation, forest and wetland cover from climate, terrain and rivers."""
    shape = slope.shape
    zeros = np.zeros(len(points))
    warm = climate.warm_season_c
    # Soil, groundwater and local relief make vegetation boundaries ragged at
    # every scale; the fine octave also hides the parent mesh's straight edges.
    patch = eroded_fbm(points, zeros, 41, 5, radius_m / 300e3, 0.55, 0.0).reshape(shape)
    fine = eroded_fbm(points, zeros, 53, 4, radius_m / fine_wavelength_m, 0.55, 0.0).reshape(
        shape
    )
    terrain = (
        np.zeros(shape)
        if position is None
        else -TERRAIN_MOISTURE * position - 0.8 * _smooth(slope, 0.1, 0.5)
    )
    water = (
        climate.precipitation_mm
        if climate.growing_mm is None
        else 0.45 * climate.precipitation_mm + 0.55 * climate.growing_mm
    )
    aridity = (
        water
        / np.maximum(climate.pet_mm, 1.0)
        * np.exp(0.45 * patch + 0.3 * fine + terrain)
    )
    if wet is not None:
        # Only drylands show river corridors; humid land is green either way.
        aridity = aridity * (1 + 15 * wet * (1 - _smooth(aridity, 0.25, 0.9)))
    veg = _smooth(aridity, 0.04, 0.8)
    # The polar treeline is no line of latitude: forest-tundra is a mosaic
    # 100-300 km wide, forest reaches poleward in sheltered valleys and along
    # rivers (Mackenzie, Lena) and gives way early on exposed uplands.
    sheltered = 0.0 if position is None else -1.2 * position
    riparian = 0.0 if wet is None else 4.0 * wet
    summer = warm + ECOTONE_C * (0.7 * patch + 0.5 * fine) + sheltered + riparian
    forest = _smooth(aridity, 0.6, 1.25) * _smooth(summer, 9, 14)
    # Flat, cool, humid lowlands drain badly into bogs and fens (West Siberian
    # Plain, Hudson Bay Lowlands): dark mottled olive and brown peatland.
    flat = 1 - _smooth(slope, 0.003 * slope_scale, 0.015 * slope_scale)
    low_ground = 1.0 if position is None else _smooth(-position, -0.3, 0.4)
    boggy = _smooth(aridity, 0.9, 1.6) * (1 - _smooth(summer, 14, 20)) * _smooth(summer, 5, 8)
    mottle = _smooth(0.6 * patch + fine, -0.1, 0.4)
    wetland = flat * low_ground * boggy * mottle
    return Vegetation(patch, fine, aridity, veg, summer, forest, wetland)


def land_colour(
    points: F64,
    radius_m: float,
    climate: PixelClimate,
    slope: F64,
    light: F64,
    wet: F64 | None = None,
    position: F64 | None = None,
    fine_wavelength_m: float = 35e3,
    volcanic: F64 | None = None,
    slope_scale: float = 1.0,
    basalt: F64 | None = None,
    overlay: WonderCover | None = None,
    ice: IcePixels | None = None,
) -> F64:
    """Continuous natural land colour (desert to forest, tundra, rock, snow, ice), shaded.

    ``wet`` (0..1, blurred river coverage) greens river corridors in drylands.
    ``position`` (-1 valley floor .. +1 ridge crest) ties the vegetation mosaic
    to the terrain: valleys gather water and soil, ridges and steep slopes shed
    them. ``fine_wavelength_m`` sets the finest mosaic scale (smaller when zoomed).
    ``slope_scale`` raises the slope thresholds for bare rock: slopes measured on
    fine pixels are steeper than the same terrain averaged over coarse ones.
    """
    shape = slope.shape
    zeros = np.zeros(len(points))
    temperature = climate.temperature_c
    cover = vegetation(
        points, radius_m, climate, slope, position, wet, fine_wavelength_m, slope_scale
    )
    patch, fine, veg, summer = cover.patch, cover.fine, cover.veg, cover.summer
    forest = cover.forest
    desert = _mix(_fill(shape, DESERT_COLD), DESERT_HOT, _smooth(temperature, 5, 18))
    hue = eroded_fbm(points, zeros, 43, 4, radius_m / 450e3, 0.5, 0.0).reshape(shape)
    hue = hue + 0.6 * fine
    desert = _mix(desert, DESERT_OCHRE, _smooth(hue, 0.0, 0.5) * 0.55)
    desert = _mix(desert, DESERT_GREY, _smooth(-hue, 0.1, 0.6) * 0.5)
    grass = _mix(_fill(shape, GRASS_COOL), GRASS_WARM, _smooth(temperature, 8, 20))
    low = _mix(desert, STEPPE, _smooth(veg, 0, 0.35))
    low = _mix(low, grass, _smooth(veg, 0.35, 0.7))
    trees = _mix(_fill(shape, FOREST_BOREAL), FOREST_TEMPERATE, _smooth(temperature, 3, 9))
    trees = _mix(trees, FOREST_TROPICAL, _smooth(temperature, 17, 23))
    colour = _mix(low, trees, forest)
    erg = erg_cover(points, radius_m, climate, slope, position, slope_scale)
    # Outside the sand seas, hyper-arid ground is stony plain (reg, hamada):
    # gravel and desert varnish darker than sand.
    hyperarid = 1 - _smooth(climate.precipitation_mm / np.maximum(climate.pet_mm, 1.0), 0.04, 0.15)
    colour = _mix(colour, REG, 0.35 * hyperarid * (1 - erg))
    sand = _mix(_fill(shape, ERG_COLD), ERG_HOT, _smooth(temperature, 6, 18))
    colour = _mix(colour, sand, 0.9 * erg)
    # Treeline near the 10 C warmest-month isotherm (Koppen ET).
    colour = _mix(colour, TUNDRA, 1 - _smooth(summer, 7.5, 10.5))
    colour = _mix(colour, WETLAND, 0.7 * cover.wetland)
    # Below the treeline vegetation holds soil on all but the steepest ground; above
    # it, rock and scree show from gentle slopes on. On Earth's ranges drawn alike
    # (ESA WorldCover on Copernicus DEM), forest belts are 1-13 % bare at any drawn
    # slope, while the wet alpine ground of the Alps and the Southern Alps is about a
    # fifth bare at slope 0.1 and three quarters from 0.35 (with slope_scale 3.5).
    alpine = 1 - _smooth(summer, 7.5, 10.5)
    steep = _smooth(slope, 0.08 * slope_scale, 0.3 * slope_scale)
    scree = _smooth(slope, 0.0, 0.1 * slope_scale)
    colour = _mix(colour, ROCK, 0.75 * (steep + alpine * (scree - steep)))
    if volcanic is not None:
        # Young lava and ash are dark; vegetation soon covers them in wet climates.
        colour = _mix(colour, VOLCANIC_ROCK, volcanic * (0.45 - 0.35 * forest))
    if basalt is not None:
        # Weathered flood basalt gives dark clay soils (the Deccan's black
        # cotton soil); forest hides them.
        colour = _mix(colour, BASALT_SOIL, basalt * (0.45 - 0.3 * forest))
    hills = _smooth(slope, 0.015 * slope_scale, 0.09 * slope_scale)
    colour = _mix(colour, BARE_DRYLAND, (1 - veg) * hills * 0.6)
    colour = _mix(colour, SNOW, perennial_snow(points, radius_m, climate, slope, light, position))
    sheet = np.zeros(shape) if ice is None else ice.cover
    if ice is not None:
        # Firn above an ice sheet's equilibrium line, bare bluish ice below it.
        firn = _smooth(ice.balance_m, -0.2, 0.05)
        colour = _mix(colour, _mix(_fill(shape, BARE_ICE), SNOW, firn), sheet)
    if overlay is not None:
        # Fresh lava is bare black rock in any climate; ash greys the ground and
        # thins the vegetation under it.
        colour = _mix(colour, ASH, 0.75 * overlay.ash * (1 - 0.4 * forest))
        colour = _mix(colour, FRESH_LAVA, 0.9 * overlay.lava)
        # An oasis: date palms and gardens around its spring.
        colour = _mix(colour, OASIS_GREEN, 0.9 * overlay.green)
    texture = eroded_fbm(points, zeros, 23, 4, radius_m / 25e3, 0.6, 0.0).reshape(shape)
    # Ice sheets carry no soil or vegetation mosaic.
    colour *= (1 + (0.045 * texture + 0.05 * patch) * (1 - 0.8 * sheet))[..., None]
    boosted = 1 + ICE_SHADE_LIMIT * np.tanh(ICE_SHADE_GAIN * (light - 1) / ICE_SHADE_LIMIT)
    light = light + sheet * (boosted - light)
    shaded = colour * (0.30 + 0.70 * np.clip(light, 0, 1.5))[..., None]
    if overlay is not None:
        # Molten rock glows by its own light; spring ponds are flat water.
        shaded = _mix(shaded, LAVA_GLOW, overlay.glow)
        shaded = _mix(shaded, LAKE, overlay.pond)
    return shaded


def perennial_snow(
    points: F64,
    radius_m: float,
    climate: PixelClimate,
    slope: F64,
    light: F64,
    position: F64 | None = None,
) -> F64:
    """0..1 cover of perennial snow and glaciers (ice sheets are drawn apart).

    They need snowfall as well as cold: the summer temperature at the
    equilibrium line rises with precipitation (Ohmura et al. 1992), so wet
    coastal ranges carry ice low and dry plateaus stay bare. The snowline also
    wanders with local climate, lies lower on shaded slopes and in hollows, and
    steep faces and wind-scoured crests shed snow and show rock between
    snowfields.
    """
    shape = slope.shape
    zeros = np.zeros(len(points))
    wander = eroded_fbm(points, zeros, 47, 4, radius_m / 40e3, 0.55, 0.0).reshape(shape)
    shade = np.clip(1 - light, -0.5, 0.8)
    hollow = 0.0 if position is None else -0.8 * position
    cold = (
        equilibrium_line_c(climate.precipitation_mm) - climate.warm_season_c
        + 1.4 * wander + 2.5 * shade + hollow
    )
    exposed = 0.0 if position is None else 0.5 * _smooth(position, 0.3, 0.8)
    shed = np.clip(0.85 * _smooth(slope, 0.3, 0.7) + exposed, 0.0, 0.9)
    return _smooth(cold, -0.8, 1.0) * (1 - shed)


def erg_cover(
    points: F64,
    radius_m: float,
    climate: PixelClimate,
    slope: F64,
    position: F64 | None,
    slope_scale: float = 1.0,
) -> F64:
    """0..1 cover of sand seas (ergs).

    Wind-blown sand gathers in the flattest, driest low ground of deserts: the
    Rub' al Khali, the Saharan ergs, the Taklamakan. Elsewhere deserts are stony
    plains (regs) and rock. About a fifth to a third of hot desert is erg.
    """
    shape = slope.shape
    arid = 1 - _smooth(climate.precipitation_mm / np.maximum(climate.pet_mm, 1.0), 0.05, 0.14)
    flat = 1 - _smooth(slope, 0.004 * slope_scale, 0.02 * slope_scale)
    low = 1.0 if position is None else _smooth(-position, -0.4, 0.3)
    zeros = np.zeros(len(points))
    patches = eroded_fbm(points, zeros, 61, 4, radius_m / 500e3, 0.5, 0.0).reshape(shape)
    return arid * flat * low * _smooth(patches, -0.05, 0.1)


def _fill(shape: tuple[int, ...], colour: RGB) -> F64:
    return np.broadcast_to(np.asarray(colour, dtype=np.float64), (*shape, 3)).copy()


def pixel_climate(result: PlanetResult, raster: FrameRaster, fields: DisplayFields) -> PixelClimate:
    """Mesh climate at each pixel, lapse-corrected to the displayed height."""
    climate = result.climate
    assert climate is not None
    mesh = result.mesh
    lapse = result.settings.climate.lapse_c_per_km
    lift = (fields.elevation_m - fields.base_m) / 1000
    return PixelClimate(
        raster.interpolate(mesh, climate.temperature_c) - lapse * lift,
        raster.interpolate(mesh, climate.warm_c) - lapse * lift,
        raster.interpolate(mesh, climate.precipitation_mm),
        raster.interpolate(mesh, climate.pet_mm),
        raster.interpolate(mesh, climate.precip_warm_mm),
    )


def parchment_inputs(
    climate: PixelClimate,
    cover: Vegetation,
    elevation_m: F64,
    land: B,
    lakes: B,
    rivers: F64,
    light: F64,
    ice: B,
    volcanoes: tuple[tuple[float, float, bool], ...] = (),
) -> ParchmentInputs:
    """Symbol-map fields from the same climate and vegetation as the atlas."""
    return ParchmentInputs(
        elevation_m, land, lakes, rivers, light,
        forest=cover.forest,
        cold=(cover.summer < 14.0) | (climate.temperature_c < 2.0),
        desert=1 - cover.veg,
        wetland=cover.wetland,
        ice=ice,
        snow=climate.warm_season_c < equilibrium_line_c(climate.precipitation_mm),
        volcanoes=volcanoes,
    )


def natural_colour(
    result: PlanetResult, raster: FrameRaster, rivers: F64, fields: DisplayFields
) -> F64:
    mesh = result.mesh
    pixel = pixel_climate(result, raster, fields)
    return land_colour(
        raster.queries,
        mesh.radius_m,
        pixel,
        fields.slope,
        fields.light,
        0.6 * rivers,
        fields.position,
        volcanic=fields.volcanic,
        ice=fields.ice,
        basalt=(
            None
            if result.forcing.flood_basalt is None
            else raster.interpolate(mesh, result.forcing.flood_basalt)
        ),
        overlay=(
            None
            if (found := wonder_cover(
                raster.queries, mesh.radius_m, result.wonders,
                2 * np.pi * mesh.radius_m / raster.shape[1],
            )) is None
            else found.reshape(raster.shape)
        ),
    )


def sea_depth_colour(depth_m: F64, light: F64) -> F64:
    sea = ramp(np.maximum(depth_m, 0), SEA_STOPS)
    return sea * (0.88 + 0.12 * np.clip(light, 0, 2) - 0.12)[..., None]


def sea_colour(fields: DisplayFields) -> F64:
    return sea_depth_colour(-fields.elevation_m, fields.light)


def relief_colour(fields: DisplayFields) -> F64:
    colour = ramp(fields.elevation_m, HYPSOMETRIC)
    return colour * (0.30 + 0.70 * np.clip(fields.light, 0, 1.5))[..., None]


def paint_water(rgb: F64, result: PlanetResult, lakes_px: NDArray[np.int64]) -> F64:
    """Lakes in water colour, closed ones in saline water's, with soft shores.

    A closed lake's area is where its evaporation balances its inflow, so it holds
    water at that area, as the Caspian, the Aral and the Great Salt Lake do, in any
    climate. Drawn as dry salt pans, closed lakes in hot deserts made salt flats
    nine times the largest on Earth.
    """
    out = rgb.copy()
    lakes = result.lakes
    if not len(lakes.level_m):
        return out
    on_lake = lakes_px >= 0
    saline = lakes.endorheic[np.maximum(lakes_px, 0)] & on_lake
    water = gaussian_filter(on_lake.astype(np.float64), 0.7)[..., None]
    share = gaussian_filter(saline.astype(np.float64), 0.7)[..., None]
    colour = _mix(_fill(on_lake.shape, LAKE), SALINE_LAKE, share[..., 0])
    return out * (1 - water) + colour * water


def paint_playa(rgb: F64, points: F64, radius_m: float, playa: B, pixel_m: float) -> F64:
    """``playa`` beds over ``rgb``: white crust in their middle, clay and damp mud at the shores.

    A playa holds water only after rare floods; the brine left behind dries to a
    salt crust in its lowest part, while clay and silt pan, damp where groundwater
    reaches the surface, line its shores. Their mottle is fixed to the world.
    Drawn in one flat colour, playas read as cut-outs at fine scales.
    """
    if not playa.any():
        return rgb
    shape = playa.shape
    inland = np.asarray(distance_transform_edt(playa), dtype=np.float64) * pixel_m
    zeros = np.zeros(len(points))

    octaves = int(np.clip(np.log2(PLAYA_MOTTLE_M / (3 * pixel_m)), 2, 8))

    def mottle(seed: int) -> F64:
        return eroded_fbm(
            points, zeros, seed, octaves, radius_m / PLAYA_MOTTLE_M, 0.6, 0.0
        ).reshape(shape)

    texture = mottle(PLAYA_SEED)
    crust = _smooth(inland / PLAYA_CRUST_M + 0.8 * texture, 0.35, 1.1)
    colour = _mix(_fill(shape, PLAYA_CLAY), PLAYA_CRUST, crust)
    damp = _smooth(mottle(PLAYA_SEED + 1), 0.05, 0.45) * (1 - 0.6 * crust)
    colour = _mix(colour, PLAYA_DAMP, 0.7 * damp)
    colour *= (1 + 0.04 * texture)[..., None]
    shore = max(0.7, PLAYA_SHORE_M / pixel_m)
    alpha = gaussian_filter(playa.astype(np.float64), shore)[..., None]
    return rgb * (1 - alpha) + colour * alpha


def runs_dry(area_m2: F64, runoff_mm: F64) -> B:
    """Where a river draining ``area_m2`` whose basin runs off ``runoff_mm`` a year is
    more likely than not to stop flowing a month or more a year (INTERMITTENT_RUNOFF).
    """
    rows = np.log(np.array(INTERMITTENT_RUNOFF))
    area_km2 = np.maximum(area_m2, 1.0) / 1e6
    return runoff_mm < np.exp(np.interp(np.log(area_km2), rows[:, 0], rows[:, 1]))


def river_ink(rivers: F64, intermittent: F64 | None) -> F64:
    """River ink: rivers in full, and intermittent rivers' dashes fainter."""
    if intermittent is None:
        return rivers
    return np.maximum(rivers, INTERMITTENT_SHOWN * intermittent)


def river_layer(
    result: PlanetResult, raster: FrameRaster, river_km2: float, supersample: int = 2
) -> tuple[F64, F64]:
    """Anti-aliased coverage (0..1) of rivers in full and of intermittent rivers' dashes
    on the world-frame raster.

    A river is drawn where it carries the water of ``river_km2`` of land at the
    land's mean runoff. One whose basin runs off so little that a river of its size
    runs dry part of the year (``runs_dry``) is drawn dashed once it drains
    ``river_km2``, as regional maps draw theirs.
    """
    mesh, flow = result.mesh, result.flow
    rows, columns = raster.shape
    frame = raster.frame
    discharge = result.lakes.discharge_m3_s
    area = flow.area_m2
    dry = runs_dry(area, 1000 * discharge * SECONDS_PER_YEAR / np.maximum(area, 1.0))
    threshold = river_threshold_m3_s(result, river_km2)
    shown = (discharge >= threshold) | (dry & (area >= river_km2 * 1e6))
    stop = ~result.land | (result.lakes.lake >= 0)
    major = (~stop) & ~ice_covered(result) & (flow.receiver >= 0) & shown
    lon = np.degrees(np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0]))
    lat = np.degrees(np.arcsin(np.clip(mesh.xyz[:, 2], -1, 1)))
    x = ((lon - frame.central_meridian_deg + 180) % 360) / 360 * columns
    y = (90 - lat) / 180 * rows
    tree = KDTree(mesh.xyz)
    links = tuple(
        (int(tree.query(a)[1]), int(tree.query(b)[1]))
        for a, b in zip(result.wonders.forks.split_xyz, result.wonders.forks.branch_xyz,
                        strict=True)
    )
    lines, joined = river_lines(
        x, y, flow.receiver, discharge, major, stop, links=links, wrap_columns=columns
    )
    widths = tapered_widths(discharge, major, columns / 4800)
    return (
        draw_river_lines(lines, joined, widths, (rows, columns), supersample, dry=dry),
        draw_intermittent(lines, widths, dry, (rows, columns), INTERMITTENT_DASH_PX, supersample),
    )


MIN_MEANDER_PX = 4.0
MEANDER_STEP_PX = 0.25  # spacing of the points a meandering river is drawn through
VALLEY_LINE_SMOOTHING = 0.5  # Gaussian sigma of a meandering river's valley line, in wavelengths
# Each bend's swing (omega of the sine-generated curve) and its reach's factor:
# drawn rivers run 1.5 times their valley (10-90 % of reaches 1.3-1.8), as eight
# of Earth's meandering reaches do (1.3-1.75, ESA WorldCover).
MEANDER_SWING_RAD = (0.85, 2.0)
MEANDER_REACH_SWING = (0.7, 1.05)
MEANDER_SWING_MAX = 1.95  # separate loops of a bend this tight stay 1.35 widths apart
MEANDER_REACH_WAVES = 1.5  # how far along the river (wavelengths) reaches' swings smooth
MEANDER_BEND_ROOM = 0.5  # largest bend amplitude times the valley line's curvature
# Bends are fixed to the place at landmark nodes along each river, at least this
# many wavelengths apart, and drawn per bend from the landmarks' marks, so every
# map that routes a river alike draws its bends alike. Landmarks this close keep
# the bends in place where maps route the river a few per cent more or less
# water, and vary the bends' lengths about as much as Earth's rivers do.
MEANDER_LANDMARK_WAVES = 0.5
# Fitting whole bends between landmarks under a wavelength apart adds bends; the
# river's own wavelength is stretched by this, so drawn bends keep one per
# wavelength on average.
MEANDER_FIT_STRETCH = 1.07
MEANDER_SEED = 1931  # bends' swings take this seed


def tapered_widths(discharge: F64, major: B, scale_px: float) -> F64:
    """River widths (pixels) tapered with discharge, the largest river shown at 2 x ``scale_px``."""
    peak = float(discharge[major].max()) if major.any() else 1.0
    return (0.4 + 1.6 * np.sqrt(np.clip(discharge / peak, 0, 1))) * scale_px


def smooth_along(values: F64, sigma: F64) -> F64:
    """Values at unit spacing along a line, smoothed by ``sigma`` samples at each point.

    Three running means of half-width ``sigma`` make a near-Gaussian of that
    sigma, which may vary along the line. The line is extended by point
    reflection about each end, so the ends keep their value and direction.
    """
    columns = values.reshape(len(values), -1)
    pad = 3 * (int(np.ceil(float(sigma.max()))) + 1)
    out = np.pad(columns, ((pad, pad), (0, 0)), mode="reflect", reflect_type="odd")
    half = np.pad(np.maximum(sigma, 0.5), pad, mode="edge")
    edges = np.arange(len(out) + 1.0)
    low = np.clip(edges[:-1] + 0.5 - half, 0, len(out))
    high = np.clip(edges[:-1] + 0.5 + half, 0, len(out))
    for _ in range(3):
        sums = np.concatenate((np.zeros((1, out.shape[1])), np.cumsum(out, axis=0)))
        out = np.stack(
            [np.interp(high, edges, column) - np.interp(low, edges, column) for column in sums.T],
            axis=1,
        ) / (high - low)[:, None]
    return out[pad:-pad].reshape(values.shape)


def range_min(values: F64, low: NDArray[np.intp], high: NDArray[np.intp]) -> F64:
    """The minimum of ``values[low[i] : high[i] + 1]`` for each i (a sparse table)."""
    table = [values]
    while 2 ** len(table) <= len(values):
        width = 2 ** (len(table) - 1)
        table.append(np.minimum(table[-1][:-width], table[-1][width:]))
    level = np.floor(np.log2(np.maximum(high - low + 1, 1))).astype(np.intp)
    out = np.empty(len(low))
    for k in np.unique(level).tolist():
        at = level == k
        out[at] = np.minimum(table[k][low[at]], table[k][high[at] - 2**k + 1])
    return out


def _blend(at: F64, values: F64) -> F64:
    """``values`` at whole numbers of ``at``, blended smoothly (cosine) in between."""
    whole = np.clip(np.floor(at).astype(np.intp), 0, len(values) - 2)
    share = (1 - np.cos(np.pi * np.clip(at - whole, 0, 1))) / 2
    return values[whole] + (values[whole + 1] - values[whole]) * share


def meander_phase(phase: F64, at: F64, marks: F64) -> tuple[F64, F64, F64]:
    """A river's bend phase, fixed to the place at its landmarks.

    ``phase`` (radians) grows down the river at its own wavelength from wherever
    the drawn river starts; ``at`` gives each node's index into it and
    ``marks`` (0..1) each node's mark, which belongs to the place. A node is a
    landmark when its mark is the least within MEANDER_LANDMARK_WAVES
    wavelengths up or down the river, so landmarks depend only on the river
    near them. Each landmark fixes the phase to a value from its mark. Between
    two landmarks the river runs the whole number of extra bends nearest its
    own wavelength; the rate of bends eases from one stretch between landmarks
    to the next along a monotone cubic through the landmarks' phases, so bends
    do not change length abruptly at a landmark. Beyond the first and last
    landmark the phase runs on at the river's own wavelength. Also returns the
    landmarks' phases and marks (the first node stands in for a river without
    landmarks).
    """
    node = np.interp(at, np.arange(len(phase)), phase)
    reach = 2 * np.pi * MEANDER_LANDMARK_WAVES
    low = np.searchsorted(node, node - reach, side="left")
    high = np.searchsorted(node, node + reach, side="right") - 1
    landmarks = np.flatnonzero(marks <= range_min(marks, low, high))
    if not len(landmarks):
        out = phase + 2 * np.pi * marks[0] - node[0]
        return out, np.array([2 * np.pi * marks[0]]), marks[:1]
    target = 2 * np.pi * ((marks[landmarks] * 1024.0) % 1.0)
    fixed = node[landmarks]
    # At each landmark the phase equals that landmark's value up to whole
    # turns, which leave the bends unchanged.
    out = phase + target[0] - fixed[0]
    if len(landmarks) == 1:
        return out, target, marks[landmarks]
    span = np.diff(fixed) / (2 * np.pi)
    turn = np.diff(target) / (2 * np.pi)
    bends = np.round(span - turn)
    bends += bends + turn <= 0.5 * span
    level = target[0] + 2 * np.pi * np.concatenate(([0.0], np.cumsum(bends + turn)))
    # Rates at the landmarks: the harmonic mean of the stretches on either side,
    # and the river's own rate at the ends where that keeps the phase rising
    # (Fritsch and Carlson 1980).
    secant = (bends + turn) / span
    rate = np.concatenate((
        [min(1.0, 3 * float(secant[0]))],
        2 / (1 / secant[:-1] + 1 / secant[1:]),
        [min(1.0, 3 * float(secant[-1]))],
    ))
    between = (phase > fixed[0]) & (phase <= fixed[-1])
    out[between] = CubicHermiteSpline(fixed, level, rate)(phase[between])
    after = phase > fixed[-1]
    out[after] = level[-1] + phase[after] - fixed[-1]
    return out, level, marks[landmarks]


def bend_keys(apex: F64, fixed: F64, marks: F64) -> tuple[F64, F64]:
    """Each bend's identity, fixed to the place: its landmark's key and its count.

    A bend at phase ``apex`` belongs to the landmark before it (``fixed``
    phases, ``marks``), and counts half-turns from that landmark. Whole turns
    added to the phase leave every count unchanged.
    """
    k = np.clip(np.searchsorted(fixed, apex, side="right") - 1, 0, len(fixed) - 1)
    return np.floor(marks[k] * 2.0**20), np.floor((apex - fixed[k]) / np.pi)


def reach_shares(s: F64, node_s: F64, marks: F64, wave: F64) -> F64:
    """How much each point at ``s`` along a river winds for its reach (0..1).

    The marks of the river's nodes (at ``node_s``), rehashed to fresh uniform
    numbers, are smoothed down the river over MEANDER_REACH_WAVES of its
    wavelengths ``wave`` (per point) and mapped back to 0..1 by their normal
    score, so reaches some bends long wind more or less than others. The shares
    belong to the place and change little with the wavelength.
    """
    ds = s[1] - s[0]
    sigma = MEANDER_REACH_WAVES * wave / ds
    values = smooth_along(np.interp(s, node_s, (marks * 65536.0) % 1.0), sigma)
    # Uniform numbers (variance 1/12) a node spacing h apart, smoothed over
    # sigma, keep h / (2 sqrt(pi) sigma) of their variance.
    gap = np.diff(node_s)
    spacing = np.maximum(np.interp(s, (node_s[1:] + node_s[:-1]) / 2, gap), ds) / ds
    return ndtr((values - 0.5) / np.sqrt(spacing / (24 * np.sqrt(np.pi) * sigma)))


def bend_swings(psi: F64, fixed: F64, marks: F64, reach: F64) -> F64:
    """Each point's swing along a river, fixed to the place.

    A bend's swing (MEANDER_SWING_RAD) is drawn from its identity
    (``bend_keys``) and blends smoothly from apex to apex; each point's
    ``reach`` share (``reach_shares``) scales it within MEANDER_REACH_SWING.
    """
    first = int(np.floor(psi[0] / np.pi)) - 1
    apex = np.arange(first, int(np.ceil(psi[-1] / np.pi)) + 2, dtype=np.float64) * np.pi
    key, count = bend_keys(apex, fixed, marks)
    identity = np.stack((key, count, np.zeros(len(key))), axis=1)
    draw = 0.5 + 0.5 * value_noise3(identity, MEANDER_SEED)
    low, high = MEANDER_SWING_RAD
    reach_low, reach_high = MEANDER_REACH_SWING
    swing = _blend(psi / np.pi - first, low + (high - low) * draw) * (
        reach_low + (reach_high - reach_low) * reach
    )
    return np.minimum(swing, MEANDER_SWING_MAX)


@dataclass(frozen=True)
class MeanderBends:
    """A meandering river's bends about its valley line, every MEANDER_STEP_PX or so."""

    valley: F64  # (n, 2) the valley line
    normal: F64  # (n, 2) its unit normal
    psi: F64  # (n,) bend phase, fixed to the place (``meander_phase``)
    wavelength: F64  # (n,) the down-valley wavelength the phase runs at
    omega: F64  # (n,) each point's swing (radians)
    fixed: F64  # landmarks' phases
    marks: F64  # landmarks' marks


def meander(
    path: F64,
    wavelength_px: F64,
    marks: F64,
    at: F64 | None = None,
    anchors: NDArray[np.intp] | None = None,
    scale_px: F64 | None = None,
) -> F64:
    """A river path wound into meanders (``meander_bends``)."""
    return meander_bends(path, wavelength_px, marks, at, anchors, scale_px)[0]


def meander_bends(
    path: F64,
    wavelength_px: F64,
    marks: F64,
    at: F64 | None = None,
    anchors: NDArray[np.intp] | None = None,
    scale_px: F64 | None = None,
) -> tuple[F64, MeanderBends | None]:
    """Wind a river path into meanders of the given (per-node) down-valley wavelength.

    Returns the wound path and its bends (None for a path too short to wind).

    The path, a drainage path that steps from pixel to pixel, is first smoothed
    into a valley line over half a wavelength; bends laid along each pixel step
    swing with its direction and cross into tangles. About that line, bends
    follow the sine-generated curve of Langbein and Leopold (1966): the
    channel's direction swings as theta = omega sin(2 pi s / M). The swing
    omega varies from bend to bend (MEANDER_SWING_RAD) and with the reach, so
    open and tight bends alternate unevenly and some reaches wind more than
    others, as alluvial rivers do; at the largest swing (MEANDER_SWING_MAX) a
    bend is 4 times longer than the valley it spans, and separate loops still
    stay 1.35 channel widths apart.
    The wavelength varies between landmarks, where the phase is fixed.
    Bends fade where the wavelength falls to MIN_MEANDER_PX, near both ends and
    near ``anchors`` (node indices, such as tributary junctions), so junctions
    and mouths stay connected, and where the valley line turns too tightly for
    them to swing without folding over.

    ``wavelength_px`` and ``marks`` belong to the river's nodes, which lie at
    fractional path indices ``at`` (spread evenly when None). The wavelength is
    averaged over ``scale_px`` (per node; ``wavelength_px`` when None), such as
    the wavelength the river would have on gentle ground everywhere. Bends belong to
    the place, not to where the drawn river starts: the phase is fixed at
    landmark nodes by their ``marks`` (``meander_phase``), each bend's swing
    comes from its landmark's mark (``bend_swings``) and its reach's from the
    marks within a few wavelengths (``reach_shares``). Everything else depends
    only on the river within about a wavelength.
    """
    step = np.hypot(*np.diff(path, axis=0).T)
    along = np.concatenate(([0.0], np.cumsum(step)))
    total = float(along[-1])
    if total < 2.0:
        return path, None
    if at is None:
        at = np.linspace(0.0, len(path) - 1.0, len(wavelength_px))
    node_s = np.interp(at, np.arange(len(path)), along)
    s = np.linspace(0.0, total, int(total / MEANDER_STEP_PX) + 1)
    ds = s[1] - s[0]
    course = np.stack((np.interp(s, along, path[:, 0]), np.interp(s, along, path[:, 1])), 1)
    # Pixel slopes flicker along a river: average the wavelength over about one.
    scale = np.interp(s, node_s, wavelength_px if scale_px is None else scale_px)
    wave = smooth_along(np.interp(s, node_s, wavelength_px), np.maximum(scale, 1.0) / ds)
    strength = np.clip(wave / MIN_MEANDER_PX - 1.0, 0.0, 1.0)
    wave = np.maximum(wave, MIN_MEANDER_PX)
    valley = smooth_along(course, VALLEY_LINE_SMOOTHING * wave * strength / ds)
    velocity = np.gradient(valley, ds, axis=0)
    speed = np.maximum(np.linalg.norm(velocity, axis=1), 1e-9)
    normal = np.stack((-velocity[:, 1], velocity[:, 0]), 1) / speed[:, None]
    turn = np.gradient(velocity, ds, axis=0)
    curvature = np.abs(velocity[:, 0] * turn[:, 1] - velocity[:, 1] * turn[:, 0]) / speed**3
    natural = np.concatenate(([0.0], np.cumsum(2 * np.pi * ds / (MEANDER_FIT_STRETCH * wave[1:]))))
    psi, fixed, fixed_marks = meander_phase(
        natural, np.interp(node_s, s, np.arange(len(s))), marks
    )
    # The wavelength the fixed phase runs at.
    wavelength = 2 * np.pi / np.maximum(np.gradient(psi, ds), 1e-9)
    swing = bend_swings(psi, fixed, fixed_marks, reach_shares(s, node_s, marks, wave))
    pins = np.concatenate(([0.0, total], [] if anchors is None else node_s[anchors]))
    nearest = np.min(np.abs(s[:, None] - pins[None, :]), axis=1)
    omega = swing * strength * np.clip(nearest / wave, 0, 1)
    # Bends shrink where they would fold over the inside of a valley bend; the
    # amplitude falls faster than the swing, so scaling the swing is enough.
    amplitude = jv(1, omega) / (np.pi * jv(0, omega)) * wavelength
    room = np.minimum(MEANDER_BEND_ROOM / np.maximum(curvature * amplitude, 1e-9), 1.0)
    index = np.arange(len(s))
    half = np.ceil(0.5 * wave / ds).astype(np.intp)
    room = range_min(room, np.maximum(index - half, 0), np.minimum(index + half, len(s) - 1))
    omega = omega * np.clip(smooth_along(room, VALLEY_LINE_SMOOTHING * wave / ds), 0, 1)
    # The sine-generated curve in closed form (Bessel series of cos and sin of
    # omega sin psi), so a slowly varying swing needs no integration and leaves
    # no drift: the channel runs ``ahead`` of the down-valley phase and ``side``
    # wavelengths across the valley line.
    j0 = jv(0, omega)
    ahead = 2 / j0 * sum(jv(k, omega) * np.sin(k * psi) / k for k in (2, 4, 6, 8))
    side = -1 / (np.pi * j0) * sum(jv(k, omega) * np.cos(k * psi) / k for k in (1, 3, 5, 7, 9))
    u = np.interp(psi + ahead, psi, s)
    base = np.stack([np.interp(u, s, valley[:, k]) for k in (0, 1)], 1)
    across = np.stack([np.interp(u, s, normal[:, k]) for k in (0, 1)], 1)
    across /= np.maximum(np.linalg.norm(across, axis=1), 1e-9)[:, None]
    wound = base + across * (side * np.interp(u, s, wavelength))[:, None]
    return wound, MeanderBends(valley, normal, psi, wavelength, omega, fixed, fixed_marks)


@dataclass(frozen=True)
class RiverLine:
    """A river drawn from its head to where it ends or joins a larger river."""

    path: F64  # (k, 2) points it is drawn through, in its network's pixel units
    chain: NDArray[np.int64]  # its nodes, head first; the path spans them evenly
    bends: MeanderBends | None = None  # its meanders, where it meanders


def main_donors(
    receiver: NDArray[np.int64], discharge: F64, major: B, rank: NDArray[np.int64] | None = None
) -> NDArray[np.int64]:
    """Each node's major donor with the largest discharge (-1 where it has none).

    Ties go to the higher ``rank`` (node index when None), so where cells are
    shared and ranked alike, so are the rivers' main stems.
    """
    donors = np.flatnonzero(major & (receiver >= 0))
    order = donors if rank is None else rank[donors]
    ranked = donors[np.lexsort((order, discharge[donors], receiver[donors]))]
    main = np.full(len(receiver), -1, dtype=np.int64)
    # The last donor of each receiver in that order wins.
    main[receiver[ranked]] = ranked
    return main


def river_lines(
    x: F64,
    y: F64,
    receiver: NDArray[np.int64],
    discharge: F64,
    major: B,
    stop: B,
    *,
    meander_px: F64 | None = None,
    meander_scale_px: F64 | None = None,
    marks: F64 | None = None,
    links: tuple[tuple[int, int], ...] = (),
    wrap_columns: float | None = None,
    rank: NDArray[np.int64] | None = None,
) -> tuple[list[RiverLine], list[tuple[F64, F64, int]]]:
    """Chaikin-smoothed river lines through nodes at pixel (x, y), and splitting links.

    The network splits into main stems: a river continues through each
    junction along its largest major donor, and every other donor's river ends
    there. The split depends only on discharge, so maps that route a place
    alike split its rivers alike, whatever part of the network they hold.
    ``meander_px`` (per node, pixels; 0 for straight reaches) adds meanders of
    that wavelength, averaged over ``meander_scale_px`` (``meander``), as
    alluvial rivers wind on gentle ground, fixed to the
    place by ``marks`` (0..1 per node; hashed from node indices when None,
    ``meander``). A river joins another where that one is
    drawn, which a meandering river's smoothed valley line moves off its nodes.
    ``links`` join node pairs that no receiver joins, such as a splitting
    river's branch; they come back as (start, end, end node). With
    ``wrap_columns``, rivers whose steps jump half that far across are skipped.
    Ties between equal rivers break by ``rank`` (node index when None).
    """
    if not major.any():
        return [], []
    donors = np.zeros(len(receiver), dtype=np.int64)
    np.add.at(donors, receiver[major & (receiver >= 0)], 1)
    main = main_donors(receiver, discharge, major, rank)
    order = np.arange(len(receiver)) if rank is None else rank
    if marks is None:
        index = np.arange(len(receiver), dtype=np.float64)
        marks = 0.5 + 0.5 * value_noise3(np.stack((index, index * 0, index * 0), axis=1), 0)
    node_marks = marks
    chains: list[list[int]] = []
    for head in np.flatnonzero(major & (donors == 0)).tolist():
        chain, node = [head], head
        while True:
            nxt = int(receiver[node])
            if nxt < 0:
                break
            chain.append(nxt)
            if stop[nxt] or not major[nxt] or main[nxt] != node:
                break
            node = nxt
        if len(chain) >= 2:
            chains.append(chain)
    # Larger rivers first, so tributaries end where those are drawn.
    chains.sort(key=lambda chain: (-float(discharge[chain[-1]]), -len(chain), int(order[chain[0]])))
    drawn = np.stack((x, y), axis=1).astype(np.float64)
    lines: list[RiverLine] = []
    for chain in chains:
        if wrap_columns is not None and np.any(np.abs(np.diff(x[chain])) > wrap_columns / 2):
            continue
        path = drawn[chain]
        for _ in range(2):
            a, b = path[:-1], path[1:]
            cut = np.empty((2 * len(a), 2))
            cut[0::2] = 0.75 * a + 0.25 * b
            cut[1::2] = 0.25 * a + 0.75 * b
            path = np.vstack((path[:1], cut, path[-1:]))
        bends = None
        if meander_px is not None and float(meander_px[chain].max()) > MIN_MEANDER_PX:
            # Two rounds of corner cutting put node k between path points 4k + 1 and 4k + 2.
            at = np.clip(4 * np.arange(len(chain), dtype=np.float64) + 1.5, 0.0, len(path) - 1.0)
            at[0], at[-1] = 0.0, len(path) - 1
            # Tributaries join at nodes with several major donors: pin the bends there.
            joins = np.flatnonzero(donors[chain] > 1)
            scale = None if meander_scale_px is None else meander_scale_px[chain]
            path, bends = meander_bends(
                path, meander_px[chain], node_marks[chain], at, joins, scale
            )
            # Its tributaries, drawn later, end at the nearest point drawn.
            own = [chain[k] for k in joins.tolist() if k < len(chain) - 1]
            if own:
                gap = np.linalg.norm(path[None, :, :] - drawn[own][:, None, :], axis=2)
                drawn[own] = path[np.argmin(gap, axis=1)]
        lines.append(RiverLine(path, np.asarray(chain, dtype=np.int64), bends))
    joined = [
        (drawn[a].copy(), drawn[b].copy(), b)
        for a, b in links
        if wrap_columns is None or abs(float(x[a] - x[b])) <= wrap_columns / 2
    ]
    return lines, joined


def draw_river_lines(
    lines: list[RiverLine],
    links: list[tuple[F64, F64, int]],
    width_px: F64,
    shape: tuple[int, int],
    supersample: int = 2,
    to_pixels: Callable[[F64], F64] | None = None,
    dry: B | None = None,
) -> F64:
    """Anti-aliased coverage (0..1) of river lines, ``width_px`` wide at each node.

    ``to_pixels`` maps the lines' units to this image's pixels (identity when None).
    Stretches of a line through ``dry`` nodes are left out (``draw_intermittent``).
    """
    rows, columns = shape
    mask = Image.new("L", (columns * supersample, rows * supersample), 0)
    draw = ImageDraw.Draw(mask)
    for line in lines:
        path = line.path if to_pixels is None else to_pixels(line.path)
        widths = line_widths(line, width_px, len(path))
        if dry is None:
            _ink_path(draw, path, widths, supersample)
            continue
        for points, width, flagged in line_pieces(line, path, widths, dry):
            if not flagged:
                _ink_path(draw, points, width, supersample)
    for a, b, node in links:
        ends = np.stack((a, b))
        ends = ends if to_pixels is None else to_pixels(ends)
        draw.line(
            (tuple(ends[0] * supersample), tuple(ends[1] * supersample)),
            fill=255, width=max(1, round(float(width_px[node]) * supersample)),
        )
    return _coverage(mask, shape)


def line_widths(line: RiverLine, width_px: F64, count: int) -> F64:
    """``width_px`` of a line's nodes at ``count`` points spread evenly along it."""
    return np.interp(
        np.linspace(0, 1, count), np.linspace(0, 1, len(line.chain)), width_px[line.chain]
    )


def line_pieces(
    line: RiverLine, path: F64, widths: F64, flag: B
) -> list[tuple[F64, F64, bool]]:
    """A line's ``path`` (and point ``widths``) cut where its nodes' ``flag`` changes.

    The path spans the line's nodes evenly. Each reach takes the flag of the node it
    flows out of, so a line's last node, the water or river it ends in, flags none
    of it. Each piece shares its end point with the next, so the pieces join.
    """
    count = len(path)
    reaches = len(line.chain) - 1
    node = np.minimum(np.floor(np.linspace(0, reaches, count)), reaches - 1).astype(np.intp)
    flags = flag[line.chain[node]]
    cuts = np.flatnonzero(flags[1:] != flags[:-1]) + 1
    starts = np.concatenate([[0], cuts])
    ends = np.concatenate([cuts, [count - 1]])
    return [
        (path[a : b + 1], widths[a : b + 1], bool(flags[a]))
        for a, b in zip(starts, ends, strict=True)
        if b > a
    ]


def dashes(points: F64, widths: F64, on_px: float, off_px: float) -> list[tuple[F64, F64]]:
    """The inked dashes of a polyline: ``on_px`` drawn, then ``off_px`` left out, repeating."""
    along = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(points, axis=0).T))])
    # Points half a pixel apart, so dashes start and end where they should.
    at = np.linspace(0.0, along[-1], max(2, int(np.ceil(along[-1] / 0.5)) + 1))
    points = np.stack([np.interp(at, along, points[:, k]) for k in range(2)], axis=1)
    widths = np.interp(at, along, widths)
    # A dash's round ends add about its width to its length.
    inked = (at[:-1] % (on_px + off_px)) < np.maximum(on_px - widths[:-1], 1.0)
    step = np.diff(at)
    out: list[tuple[F64, F64]] = []
    for run in np.split(np.arange(len(step)), np.flatnonzero(np.diff(inked.astype(np.int8))) + 1):
        if len(run) and inked[run[0]]:
            out.append((points[run[0] : run[-1] + 2], widths[run[0] : run[-1] + 2]))
    return out


def draw_intermittent(
    lines: list[RiverLine],
    width_px: F64,
    dry: B,
    shape: tuple[int, int],
    dash_px: tuple[float, float],
    supersample: int = 2,
) -> F64:
    """Anti-aliased coverage of the stretches of river lines through ``dry`` nodes, dashed.

    Maps draw rivers that stop flowing part of the year as dashed lines.
    """
    rows, columns = shape
    mask = Image.new("L", (columns * supersample, rows * supersample), 0)
    draw = ImageDraw.Draw(mask)
    for line in lines:
        widths = line_widths(line, width_px, len(line.path))
        for points, width, flagged in line_pieces(line, line.path, widths, dry):
            if flagged:
                for dash, dash_width in dashes(points, width, *dash_px):
                    _ink_path(draw, dash, dash_width, supersample)
    return _coverage(mask, shape)


def draw_paths(paths: list[tuple[F64, F64]], shape: tuple[int, int], supersample: int = 2) -> F64:
    """Anti-aliased coverage (0..1) of polylines given as (points, width at each point)."""
    rows, columns = shape
    mask = Image.new("L", (columns * supersample, rows * supersample), 0)
    draw = ImageDraw.Draw(mask)
    for path, width in paths:
        _ink_path(draw, path, width, supersample)
    return _coverage(mask, shape)


def _ink_path(draw: ImageDraw.ImageDraw, path: F64, width: F64, supersample: int) -> None:
    for k in range(len(path) - 1):
        a, b = path[k] * supersample, path[k + 1] * supersample
        w = max(1, round(float(width[k]) * supersample))
        draw.line((tuple(a), tuple(b)), fill=255, width=w)
        if w >= 3:
            # Wide channels join their segments with round elbows, not notches.
            r = w / 2
            draw.ellipse((b[0] - r, b[1] - r, b[0] + r, b[1] + r), fill=255)


def _coverage(mask: Image.Image, shape: tuple[int, int]) -> F64:
    rows, columns = shape
    mask = mask.resize((columns, rows), Image.Resampling.LANCZOS)
    return np.asarray(mask, dtype=np.float64) / 255.0


def blend_coast(land_rgb: F64, sea_rgb: F64, land: B, cover: F64, *, wrap: bool = False) -> F64:
    """Land over sea, mixed by each pixel's land share ``cover`` along the coast.

    Each colour is valid only on its own side of the pixel-centre mask ``land``,
    so a coast pixel takes the other side's colour from its neighbours there.
    """
    rgb = np.where(land[..., None], land_rgb, sea_rgb)
    rows, columns = np.nonzero((cover > 0) & (cover < 1))
    if not len(rows):
        return rgb
    height, width = land.shape
    own_land = land[rows, columns]
    # Mean land colour of the land neighbours, or sea colour of the sea neighbours.
    total, count = np.zeros((len(rows), 3)), np.zeros(len(rows))
    for dr in (-1, 0, 1):
        r = np.clip(rows + dr, 0, height - 1)
        for dc in (-1, 0, 1):
            c = (columns + dc) % width if wrap else np.clip(columns + dc, 0, width - 1)
            other = land[r, c] != own_land
            total += np.where(
                other[:, None], np.where(own_land[:, None], sea_rgb[r, c], land_rgb[r, c]), 0.0
            )
            count += other
    around = total / np.maximum(count, 1)[:, None]
    share = np.where(own_land, cover[rows, columns], 1 - cover[rows, columns])
    share = np.where(count > 0, share, 1.0)
    rgb[rows, columns] = rgb[rows, columns] * share[:, None] + around * (1 - share[:, None])
    return rgb


def compose(
    land_rgb: F64,
    sea_rgb: F64,
    land_px: B,
    cover: F64,
    rivers: F64,
    result: PlanetResult,
    lakes_px: NDArray[np.int64],
    slope: F64 | None = None,
    perennial: F64 | None = None,
) -> Image.Image:
    """The world map: land over sea (anti-aliased by ``cover``), lakes, rivers and falls.

    ``rivers`` is the river ink; falls are drawn on ``perennial`` rivers (all
    ``rivers`` when None).
    """
    rgb = blend_coast(land_rgb, sea_rgb, land_px, cover, wrap=True)
    rgb = paint_water(rgb, result, lakes_px)
    alpha = (0.9 * rivers)[..., None]
    rgb = rgb * (1 - alpha) + np.asarray(RIVER, dtype=np.float64) * alpha
    if slope is not None:
        falling = rivers if perennial is None else perennial
        rgb = paint_falls(rgb, falling * land_px, slope, ATLAS_FALLS_SLOPE)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def paint_falls(rgb: F64, rivers: F64, slope: F64, steep: float) -> F64:
    """White spray where a river drops over a face steeper than ``steep`` (m/m).

    Rivers leaving a great cliff, a tepui or a chasm wall fall rather than flow,
    as at Angel Falls off Auyan-tepui and Kaieteur off the Pakaraima scarp.
    """
    falls = gaussian_filter((rivers > 0.4) * smoothstep_array(slope, steep, 1.6 * steep), 0.8)
    spray = np.clip(1.6 * falls, 0, 0.85)[..., None]
    return rgb * (1 - spray) + np.asarray(SPRAY, dtype=np.float64) * spray


def planet_parchment(
    result: PlanetResult, rasters: PlanetRasters, fields: DisplayFields, rivers: F64, ice: B
) -> Image.Image:
    """The world as a hand-drawn map: symbols for mountains, forests and water."""
    raster = rasters.raster
    climate = pixel_climate(result, raster, fields)
    cover = vegetation(
        raster.queries, result.mesh.radius_m, climate, fields.slope, fields.position,
        0.6 * rivers,
    )
    rows, columns = raster.shape
    frame = raster.frame
    v = result.volcanoes
    marks: list[tuple[float, float, bool]] = []
    for k in np.flatnonzero(v.kind != SEAMOUNT):
        x, y, z = (float(c) for c in v.xyz[k])
        lon = np.degrees(np.arctan2(y, x))
        lat = np.degrees(np.arcsin(np.clip(z, -1, 1)))
        if v.height_m[k] > 2000:  # only the great volcanoes get their own symbol
            marks.append((
                ((lon - frame.central_meridian_deg + 180) % 360) / 360 * columns,
                (90 - lat) / 180 * rows,
                bool(v.active[k]),
            ))
    inputs = parchment_inputs(
        climate, cover, fields.elevation_m, rasters.land_px, rasters.lakes_px >= 0, rivers,
        fields.light, ice, tuple(marks),
    )
    symbol_px = float(np.clip(columns / 170, 10, 30))
    return parchment_image(inputs, result.settings.seed, symbol_px)


def volcano_markers(atlas: Image.Image, result: PlanetResult, raster: FrameRaster) -> Image.Image:
    """The atlas with land volcanoes marked: red for active, dark for extinct."""
    marked = atlas.copy()
    draw = ImageDraw.Draw(marked)
    rows, columns = raster.shape
    frame = raster.frame
    v = result.volcanoes
    size = max(3, round(columns / 960))
    for k in np.flatnonzero(v.kind != SEAMOUNT):
        x, y, z = (float(c) for c in v.xyz[k])
        lon = np.degrees(np.arctan2(y, x))
        lat = np.degrees(np.arcsin(np.clip(z, -1, 1)))
        px = ((lon - frame.central_meridian_deg + 180) % 360) / 360 * columns
        py = (90 - lat) / 180 * rows
        colour = (235, 50, 20) if v.active[k] else (45, 35, 35)
        draw.polygon(
            [(px, py - size), (px - size, py + size), (px + size, py + size)],
            outline=colour, width=max(1, size // 3),
        )
    return marked

