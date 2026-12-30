# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Tile cache and regional window products for planet detail (experimental M6)."""

import json
import os
from dataclasses import asdict, dataclass
from functools import cache, partial
from hashlib import sha256
from pathlib import Path
from typing import Any, cast

import numpy as np
import rasterio
from affine import Affine
from numpy.typing import NDArray
from PIL import Image
from rasterio.crs import CRS
from scipy.ndimage import (
    distance_transform_edt,
    gaussian_filter,
    map_coordinates,
    maximum,
    mean,
    sum_labels,
)
from scipy.spatial import KDTree

from map_maker.terrain.adapters.build_identity import canonical_json, file_sha256
from map_maker.terrain.adapters.known_mask import paint_unknown
from map_maker.terrain.adapters.map_cover import cover_colour
from map_maker.terrain.adapters.map_instances import draws_trees, window_places, window_trees
from map_maker.terrain.adapters.map_parchment import parchment_image
from map_maker.terrain.adapters.map_topographic import topographic_image
from map_maker.terrain.adapters.planet_natural import (
    HYPSOMETRIC,
    ICE_SMOOTHING_SPACINGS,
    ICE_UNDULATION_FINEST_M,
    INTERMITTENT_DASH_PX,
    LAKE,
    REGION_FALLS_SLOPE,
    RIVER,
    SALINE_LAKE,
    IcePixels,
    RiverLine,
    blend_coast,
    draw_belts,
    draw_intermittent,
    draw_river_lines,
    erg_cover,
    ice_surface,
    ice_undulation,
    land_colour,
    paint_falls,
    paint_playa,
    parchment_inputs,
    perennial_snow,
    ramp,
    river_ink,
    river_lines,
    runs_dry,
    sea_depth_colour,
    shading,
)
from map_maker.terrain.adapters.planet_oxbows import draw_oxbows, wet_share
from map_maker.terrain.adapters.planet_render import edge_coverage
from map_maker.terrain.domain.planet import REGION_LEVELS, REGIONAL_ALGORITHM, RegionalSettings
from map_maker.terrain.domain.seeds import stage_seed
from map_maker.terrain.pipeline.planet_climate import (
    budyko_runoff,
    potential_evapotranspiration,
)
from map_maker.terrain.pipeline.planet_coast import (
    Coastline,
    coastline,
    level_finest_m,
    window_finest_m,
)
from map_maker.terrain.pipeline.planet_courses import course_sequences
from map_maker.terrain.pipeline.planet_cover import (
    LandCover,
    LocalClimate,
    cover_classes,
    land_cover,
    river_belt_m,
)
from map_maker.terrain.pipeline.planet_detail import eroded_fbm, graph_carve, graph_flow
from map_maker.terrain.pipeline.planet_evolution import COURSE_STEP_M, CoursePaths
from map_maker.terrain.pipeline.planet_grid import GridCells, WorldGrid, cell_marks
from map_maker.terrain.pipeline.planet_ice import equilibrium_line_c
from map_maker.terrain.pipeline.planet_kernels import (
    accumulate,
    downstream_order,
    priority_flood,
    spread_lakes,
)
from map_maker.terrain.pipeline.planet_mesh import fibonacci_nodes, mesh_from_triangles
from map_maker.terrain.pipeline.planet_patch import forward_aeqd, inverse_aeqd
from map_maker.terrain.pipeline.planet_regional import (
    LAKE_CORE_COVER,
    RegionalParent,
    TileGround,
)
from map_maker.terrain.pipeline.planet_small_lakes import (
    SMALL_LAKE_STAGE,
    LakeSites,
    basin_depth,
    lake_sites,
)
from map_maker.terrain.pipeline.planet_tiles import ReliefWarp, TileGrid, TileSurface, blend
from map_maker.terrain.pipeline.planet_volcanism import edifice_height, sea_floor_with_volcanoes
from map_maker.terrain.pipeline.planet_wonders import (
    WonderCover,
    wonder_cover,
    wonder_relief,
)

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

REGION_SCHEMA = "map-maker.planet-region"
REGION_VERSION = 1
# Display-only regional relief (never exported). Regional pixels are a few
# hundred metres, far below the 5 km tile mesh, so mountains need sub-tile
# ridges and valleys; slopes need far less exaggeration than the world preview.
# Hillshade sees slopes scaled to level 1 (``window_shading``), so this is level
# 1's exaggeration; in effect provinces get 1.3 and local windows 0.58.
REGION_EXAGGERATION = 2.9
REGION_MOSAIC_WAVELENGTH_M = 8e3
# Runoff (m/yr) of land without a climate: a river's discharge is its drainage
# times this. With a climate it is the planet's land mean (``WindowRunoff``).
MEAN_RUNOFF_M_YR = 0.3
CHANNEL_WIDTH_PER_ROOT_Q = 4.8  # bankfull width (m) per sqrt(discharge in m^3/s)
RIVER_DISPLAY_Q_M3_S = 10_000.0  # discharge drawn at full display width
DUNE_SPACING_M = 2500.0
DUNE_HEIGHT_M = 45.0
DUNE_LENGTH_M = 30e3  # linear dunes run tens of kilometres along the wind
DUNE_SEED = 71
DUNE_STREAK_STD = 0.12  # spread of dune noise averaged along the wind (measured: 0.11-0.14)
DUNE_CREST_WIDTH = 0.45  # crest half-width, in streak spreads about a zero contour
TRAP_STEP_M = 150.0  # thickness of the lava-flow packages that form benches
# Flows thicken and thin along their length and the pile warps gently, so a bench
# wanders up and down by up to this share of a package over TRAP_WANDER_M...
TRAP_WANDER = 0.3
TRAP_WANDER_M = 12e3
# ...and weathering and soil mantle wear benches down on some slopes, not on others.
TRAP_WEAR_M = 20e3
TRAP_SEED = 79
# Flows lie flat on ground rising as a shield or swell does and are folded and tilted
# where ground rises as fast as a minor range (the planet strips them from faster ground).
TRAP_FOLDED_UPLIFT_M_YR = (3e-4, 1e-3)
ROUTE_PAD = 1.25  # rivers are routed over this multiple of a window's radius
ROUTE_GRID_STAGE = "planet.route-grid"  # the jitter of the world's routing cells
WALL_CELLS = 2.0  # a ring this many cells wide beyond the routing reach holds its walls
RIVER_MARK_SEED = 47  # route cells' marks, which fix river bends to the place
ENTRY_WALL_M = 1e4  # beyond the rim where parent rivers enter: above any spill
ENTRY_SEAL_PASSES = 6  # times the rim is closed where an inherited river leaks back out
POND_DEPTH_M = 10.0  # filled depressions deeper than this hold water or a playa
# Basins of lakes below the planet mesh (ADR-0126) fill to their spill level:
# water stands where ground lies this far below it.
LAKE_EDGE_M = 0.5
# A river fills a hollow on its course with sediment unless the hollow holds more
# than its catchment delivers while a lake lasts. The global mean yield, about
# 170 t/km2 a year (Milliman and Farnsworth 2011), is 0.1 mm a year of deposit
# over the catchment; lakes on rivers are young, about the Holocene's 10 kyr.
SEDIMENT_YIELD_M_YR = 1e-4
HOLLOW_AGE_YR = 1e4
PLAYA_SHARE = 0.25  # a playa bed spans this share of its basin's depth
PLAYA_MIN_M = 20.0
PLAYA_MAX_M = 400.0
POND_LAKE_ARIDITY = 0.65  # ponds hold standing water above this P/PET
LAKE_SHORE_M = 2.0  # lake pixels lie at most this far above the lake level
# A drawn river near its lake runs within LAKE_SHORE_M of the lake's level for 150 km
# (a big river's floodplain graded to the lake), and the lake reached up its valley
# as a thin arm, where the river stopped. Lake water reaches no farther up a drawn
# river than this many level spacings from the parent's lake.
LAKE_COURSE_SPACINGS = 2.0
# Pixel slopes at ~0.5 km are ~4x those of the same terrain on ~7 km world pixels.
REGION_SLOPE_SCALE = 3.5
LOCAL_SPACING_M = REGION_LEVELS[-1].spacing_km * 1e3  # single trees belong to the local level
CROWN_TINT = 0.25  # shade spread between single tree crowns
# Finer levels resolve steeper slopes. Colour thresholds were set on level-1
# windows, so colour and hillshade see every window's slopes scaled to that 5 km
# mesh by ``slope_factor``, and the same ground keeps its rock, vegetation and
# shading at every level. On Copernicus ranges, slopes at pixels a third of each
# level's spacing steepen as (spacing + REGION_HILLSLOPE_M)^-0.5: x1.7-2.4 from a
# 5 km to a 1 km mesh, but x1.2-1.9 from 1 km to 200 m, since hillslopes are planar
# below a few hundred metres (ADR-0122).
REGION_SLOPE_SPACING_M = 5000.0
REGION_SLOPE_EXPONENT = 0.5
REGION_HILLSLOPE_M = 300.0
# Below a 1 km mesh, ground that erodes fast stands near threshold slopes and
# steepens less: in basins dated by cosmogenic 10Be, slopes steepen x1.6 from pixels
# of 333 m to 67 m where the ground erodes slower than 0.15 mm/yr and x1.33 where it
# erodes faster than 0.84 mm/yr (ADR-0132). Below REGION_FINE_SPACING_M the exponent
# falls from REGION_SLOPE_EXPONENT to REGION_FAST_EXPONENT between those rates
# (REGION_FAST_RATES, m/yr), log-linearly; the parent's uplift stands in for the rate.
REGION_FINE_SPACING_M = 1000.0
REGION_FAST_EXPONENT = 0.3
REGION_FAST_RATES = (1.5e-4, 8.4e-4)
# Every level resolves what the level-1 mesh resolves, so in the hillshade the
# slope of relief smoothed over a Gaussian of half its spacing counts in full at
# every level; only finer relief steepens with finer meshes and is scaled
# (ADR-0116). Colours scale the whole slope (ADR-0120).
REGION_SLOPE_RESOLVED_M = 2500.0
# Terrain position, valley floor to ridge crest, compares height with the ground's
# Gaussian means: (sigma in m, weight, height in m that reads as fully above them);
# display relief within 3 km, the height colours see over 15 km (``window_position``).
REGION_POSITION_SCALES = ((3e3, 0.5, 80.0), (15e3, 0.5, 300.0))
REGION_DETAIL_SEED = 17
# Display detail stands in for Earth's relief about each level's mesh spacing s:
# on Copernicus ranges its rms about the Gaussian mean over half a spacing is
# s * REGION_RELIEF_RMS * (1 - exp(-t / REGION_RELIEF_SLOPE)), t the resolved
# slope, at every spacing from 200 m to 5 km (``earth_relief``). Detail adds what a
# window's relief lacks of it, about its own spacing and every coarser level's,
# so a finer map keeps the relief its region draws (ADR-0122). Its height had
# followed tile height and shrunk as spacing^0.5: region maps drew two thirds of Earth's
# relief about their mesh and local maps twice it.
REGION_RELIEF_RMS = 0.115
REGION_RELIEF_SLOPE = 0.22
# Ground that erodes faster has more relief about a mesh at the same resolved slope,
# up to a rate where it stands at threshold slopes about that spacing; that rate
# grows with the spacing (ADR-0132). In 1,826 basins dated by cosmogenic 10Be
# (OCTOPUS), relief about a spacing is ``earth_relief`` times the share at
# saturation from the saturation rate up, and that share divided by the factor for
# each tenfold slower rate; the parent's rock uplift stands in for the rate, as at
# steady state. Rows: (spacing m, share at saturation, saturation rate m/yr, factor
# per tenfold slower), interpolated in log spacing.
REGION_RELIEF_BY_RATE = (
    (200.0, 0.89, 1.0e-4, 1.19),
    (1000.0, 1.19, 5.7e-4, 1.16),
    (5000.0, 1.55, 1.4e-3, 1.39),
)
REGION_SLOWEST_RATE = 5e-6  # m/yr: the slowest basins dated; slower ground counts as it
REGION_DETAIL_WAVELENGTH = 2.0  # mesh spacings
REGION_DETAIL_OCTAVES = 3
REGION_COARSE_OCTAVES = 2  # of a coarser level's band; the next band draws the rest
REGION_DETAIL_GAIN = 0.95  # per-octave gain far above REGION_HILLSLOPE_M
# Detail draws this share of each band's deficit. Its noise puts about two thirds of
# its rms about the band's mesh (0.45-0.67 from 200 m to 5 km) and the rest at
# wavelengths the mesh resolves; drawn at 0.8, about half the deficit lands about the
# mesh and valleys carved into it make up the rest, so provinces and local maps carry
# Earth's relief at their erosion rate (ADR-0132).
REGION_DETAIL_SCALE = 0.8
DETAIL_MEAN_SAMPLES = 20_000
REGION_CARVE_ERODIBILITY = 0.4  # K * dt for valley carving (m^0)
REGION_CARVE_STEPS = 4
# Display valleys stand in for drainage a level's mesh cannot resolve, so their
# network and width belong to the level, not to the pixels it is drawn at: they
# are carved on routing cells a third of the mesh spacing and widened over 1.3 of
# those cells (ADR-0118, ADR-0121). Carved on cells of the pixel size, finer
# pixels drew a denser network of narrower gorges and coarser ones a sparser one:
# a local map drawn at an eighth of its spacing read 5.5 luminance levels darker
# than at a third, and its province at two thirds 2.2 brighter.
REGION_VALLEY_CELLS = 3.0  # valley cells per mesh spacing
REGION_VALLEY_WIDTH = 1.3  # Gaussian width of a valley, in valley cells
# Valleys carry most of Earth's relief below a mesh: they cut at most this many
# times the rms detail their band adds, so ground that lacks none gains none.
REGION_VALLEY_DEPTH = 20.0


class TileStore:
    """Tiles for one parent and one set of regional settings, written atomically."""

    def __init__(
        self, root: Path, parent_sha256: str, settings: RegionalSettings, level: int = 1
    ) -> None:
        key = sha256(
            canonical_json(
                {
                    "parent": parent_sha256,
                    "algorithm": REGIONAL_ALGORITHM,
                    "level": level,
                    "settings": asdict(settings),
                }
            )
        ).hexdigest()[:24]
        self.directory = root / key
        self.key = key

    def path(self, tile: int) -> Path:
        return self.directory / f"tile-{tile:05d}.npz"

    def has(self, tile: int) -> bool:
        return self.path(tile).is_file()

    def save(self, tile: int, result: TileGround) -> None:
        self.directory.mkdir(parents=True, exist_ok=True)
        pending = self.directory / f".tile-{tile:05d}-{os.getpid()}.npz"
        with pending.open("wb") as stream:
            np.savez_compressed(
                stream,
                allow_pickle=False,
                xyz=result.region.mesh.xyz.astype("<f8"),
                triangles=result.region.mesh.triangles.astype("<i4"),
                elevation_m=np.where(result.land, result.elevation_m, 0.0).astype("<f8"),
            )
            stream.flush()
            os.fsync(stream.fileno())
        pending.replace(self.path(tile))

    def load(self, tile: int, radius_m: float) -> TileSurface:
        with np.load(self.path(tile), allow_pickle=False) as data:
            mesh = mesh_from_triangles(
                data["xyz"].astype(np.float64), data["triangles"].astype(np.int64), radius_m
            )
            return TileSurface(mesh, data["elevation_m"].astype(np.float64))


@dataclass(frozen=True)
class RegionWindow:
    centre: tuple[float, float]
    radius_m: float
    pixels: int
    elevation_m: F64  # (pixels, pixels); NaN outside the window circle
    land: B
    land_cover: F64  # share of each pixel on land, for anti-aliased coasts
    climate: LocalClimate | None
    rivers: F64  # anti-aliased river coverage 0..1
    points: F64  # pixel unit vectors (pixels * pixels, 3)
    tiles: tuple[int, ...]
    planet_m: float
    lapse_c_per_km: float
    volcanic: F64  # 0..1 cover of young volcanic edifices near summits
    lakes: B  # lake water (parent lakes with shores on the regional relief)
    salt: B  # dry salt pans of hot, arid closed lakes
    basalt: F64  # 0..1 flood-basalt cover
    wind: F64 | None  # (pixels, pixels, 2) annual mean wind (east, north) in m/s
    playa: B  # dry closed basins of the regional relief (ephemeral lakes)
    valleys_m: F64  # how deep display valleys cut the rough relief (``display_valleys``)
    # (REGION_POSITION_SCALES, pixels, pixels): how the planet's ground beyond the
    # window disc moves each terrain-position mean (``window_surroundings``)
    surroundings_m: F64
    uplift_m_yr: F64  # the parent's rock uplift, which display detail grows with
    detail_spacing_m: float = 5000.0  # node spacing of the detail level shown
    seed: int = 0  # planet master seed: display detail belongs to the world
    cover: WonderCover | None = None  # lava, ash and glow of the wonders
    ice_surface_m: F64 | None = None  # ice-sheet surface (ADR-0093); NaN off the ice
    ice_balance_m: F64 | None = None  # its surface mass balance (m of ice a year)
    # The level spacings whose relief display detail adds, coarsest first, ending
    # with ``detail_spacing_m`` (only that spacing if empty).
    detail_bands_m: tuple[float, ...] = ()
    intermittent: F64 | None = None  # dashed coverage of rivers that run dry part of the year
    river_belts: F64 | None = None  # share of each pixel within river belts (``draw_belts``)

    @property
    def pixel_m(self) -> float:
        return 2 * self.radius_m / self.pixels

    def drawn_rivers(self) -> F64:
        """River ink: rivers in full, intermittent rivers dashed and fainter."""
        return river_ink(self.rivers, self.intermittent)


def window_points(
    lon: float, lat: float, radius_m: float, pixels: int, planet_m: float
) -> tuple[F64, B]:
    centres = (np.arange(pixels) + 0.5) / pixels * 2 * radius_m - radius_m
    gx, gy = np.meshgrid(centres, -centres)
    return inverse_aeqd(gx.ravel(), gy.ravel(), lon, lat, planet_m), np.hypot(gx, gy) <= radius_m


def compose_window(
    parent: RegionalParent,
    grid: TileGrid,
    tiles: dict[int, TileSurface],
    centre: tuple[float, float],
    radius_km: float,
    pixels: int,
    river_km2: float,
    *,
    relief: ReliefWarp,
    spacing_m: float = 5000.0,
    bands_m: tuple[float, ...] = (),
    pad: float = ROUTE_PAD,
    planet: RegionalParent | None = None,
) -> RegionWindow:
    """A regional window: relief and colour on its pixels, waters from the world's cells.

    Steepest descent depends on where cells lie, so rivers, lakes and ponds are
    worked out on cells fixed to the sphere (``window_hydrology``) and drawn into
    the window's pixels: windows that share a cell size draw the same waters
    where they overlap. Drainage has to start somewhere, so it is routed over
    ``pad`` times the radius, which keeps that start outside the visible map.
    The tiles' blend is sampled where ``relief`` moves each point
    (``ReliefWarp.for_window``). ``planet`` (``parent`` if None, as at level 1)
    holds the ground around the window (``window_surroundings``). ``bands_m`` are
    the level spacings display detail draws (``display_rough``).
    """
    radius_m = radius_km * 1e3
    planet_m = parent.mesh.radius_m
    points, inside = window_points(*centre, radius_m, pixels, planet_m)
    pixel_m = 2 * radius_m / pixels
    finest = window_finest_m(spacing_m, pixel_m)
    coast = coastline(parent.world)
    sites = window_lake_sites(parent, centre, pad * radius_m, spacing_m)
    ground = window_relief(parent, grid, tiles, relief, coast, points, inside, finest, sites)
    elevation, land, islands = ground.elevation, ground.land, ground.islands
    climate = regional_climate(parent, points, elevation, land)

    def on_land(row: F64, column: F64) -> B:
        sub = inverse_aeqd(column * pixel_m - radius_m, radius_m - row * pixel_m, *centre, planet_m)
        own = islands[np.floor(row).astype(np.intp), np.floor(column).astype(np.intp)]
        return own | coast.contains(sub, finest, parent.settings.seed)

    # The share of land in each pixel, so coasts are drawn anti-aliased.
    land_cover = edge_coverage(ground.drawn | islands, on_land)
    ice_surface, ice_balance = window_ice(parent, points, elevation, land, pixel_m, spacing_m)
    hydrology = window_hydrology(
        parent, grid, tiles, relief, coast, centre, radius_m, pad * radius_m, pixel_m,
        river_km2, spacing_m, sites,
    )
    network = hydrology.network
    widths = river_widths(network.discharge, pixel_m, pixels)
    coverage = draw_river_lines(
        network.lines, network.links, widths, (pixels, pixels), dry=network.intermittent
    )
    dashed = draw_intermittent(
        network.lines, widths, network.intermittent, (pixels, pixels), INTERMITTENT_DASH_PX
    )
    belts = draw_belts(
        network.lines, river_belt_m(network.discharge) / pixel_m, (pixels, pixels),
        network.intermittent,
    )
    lakes, salt, playa = hydrology.drawn.at(points, elevation, land)
    cover = (
        None
        if parent.wonders is None
        or (found := wonder_cover(points, planet_m, parent.wonders, finest)) is None
        else found.reshape((pixels, pixels))
    )
    if cover is not None:
        # An erupting vent holds molten rock, never water.
        molten = cover.glow > 0.2
        lakes, salt, playa = lakes & ~molten, salt & ~molten, playa & ~molten
    room = land & ~lakes & ~playa
    if ice_surface is not None:
        # Ice sheets hold no open water; their meltwater runs beneath them.
        iced = ice_surface > elevation
        lakes, salt, playa = lakes & ~iced, salt & ~iced, playa & ~iced
        coverage = np.where(iced, 0.0, coverage)
        dashed = np.where(iced, 0.0, dashed)
        belts = np.where(iced, 0.0, belts)
        room &= ~iced
    if cover is not None:
        room &= cover.glow <= 0.2
    # Meandering rivers leave oxbow lakes on their floodplains (ADR-0127).
    wet = None if climate is None else wet_share(climate.precipitation_mm, climate.pet_mm)
    oxbows = draw_oxbows(network.lines, widths, coverage, room, wet)
    coverage = np.where(land & ~lakes, np.maximum(coverage, oxbows), 0.0)
    dashed = np.where(land & ~lakes, dashed, 0.0)
    belts = np.where(land & ~lakes, belts, 0.0)
    # Display valleys are carved on the routing cells, once per window.
    uplift = parent.sample(points, parent.steady_uplift + parent.pulse_uplift).reshape(
        pixels, pixels
    )
    valleys = np.zeros((pixels, pixels))
    if land.any():
        rough = display_rough(
            elevation, land, uplift, points, pixel_m, spacing_m, parent.settings.seed, planet_m,
            bands_m,
        ).rough
        cells = valley_cells(
            hydrology.cells, centre, radius_m, valley_cell_m(spacing_m),
            parent.settings.seed,
        )
        valleys = display_valleys(rough, land, cells, centre, radius_m, pixel_m)
    return RegionWindow(
        centre,
        radius_m,
        pixels,
        elevation,
        land,
        land_cover,
        climate,
        coverage,
        points,
        tuple(sorted(tiles)),
        planet_m,
        parent.settings.climate.lapse_c_per_km,
        ground.volcanic,
        lakes,
        salt,
        (
            np.zeros((pixels, pixels))
            if parent.flood_basalt is None
            else np.clip(parent.sample(points, parent.flood_basalt), 0, 1).reshape(pixels, pixels)
        ),
        (
            None
            if parent.wind_east is None or parent.wind_north is None
            else np.stack(
                (parent.sample(points, parent.wind_east), parent.sample(points, parent.wind_north)),
                axis=-1,
            ).reshape(pixels, pixels, 2)
        ),
        playa,
        valleys,
        window_surroundings(planet or parent, centre, radius_m, points, inside),
        uplift,
        spacing_m,
        parent.settings.seed,
        cover,
        ice_surface,
        ice_balance,
        bands_m,
        dashed,
        belts,
    )


@dataclass(frozen=True)
class WindowRelief:
    """The relief of a window's cells: the tiles' blend and what the window draws on it."""

    elevation: F64  # NaN outside the window
    blended: F64  # the tiles' blend alone (0 outside)
    land: B  # land inside the window, volcanic islands included
    drawn: B  # the authored land
    islands: B  # volcanic islands beyond the authored coast
    volcanic: F64  # 0..1 cover of young volcanic edifices near summits
    basins: F64  # depth dug for lakes below the planet mesh (ADR-0126)


def window_lake_sites(
    parent: RegionalParent, centre: tuple[float, float], reach_m: float, spacing_m: float
) -> LakeSites:
    """The sites of lakes below the planet mesh that a level draws within ``reach_m``."""
    planet_m = parent.mesh.radius_m
    middle = inverse_aeqd(np.zeros(1), np.zeros(1), *centre, planet_m)[0]
    return lake_sites(
        parent.small_lakes_at, middle, reach_m, spacing_m, planet_m,
        stage_seed(parent.settings.seed, SMALL_LAKE_STAGE),
    )


def window_relief(
    parent: RegionalParent,
    grid: TileGrid,
    tiles: dict[int, TileSurface],
    relief: ReliefWarp,
    coast: Coastline,
    points: F64,
    inside: B,
    finest_m: float,
    lakes: LakeSites | None = None,
) -> WindowRelief:
    """The tiles' blend at ``points`` (cells shaped like ``inside``), with volcanoes,
    crater floors, wonders and the basins of ``lakes`` drawn on it and the sea floor
    around it."""
    shape = inside.shape
    planet_m = parent.mesh.radius_m
    drawn = coast.contains(points, finest_m, parent.settings.seed).reshape(shape)
    land = drawn & inside
    floor = parent.sea_floor_m
    if floor is None:
        floor = np.where(parent.land, 0.0, -2000.0)
    sea = parent.sample(points, floor).reshape(shape)
    blended = np.zeros(inside.size)
    blended[inside.ravel()] = blend(grid, tiles, relief(points[inside.ravel()], planet_m))
    elevation = blended = blended.reshape(shape)
    volcanic = np.zeros(shape)
    if parent.volcanoes is not None and parent.volcanic_m is not None:
        # Draw volcanoes sharply at pixel scale on the regional relief and sea floor.
        sharp = edifice_height(points, planet_m, parent.volcanoes).reshape(shape)
        floor_only = sea - parent.sample(
            points, np.where(parent.land, 0.0, parent.volcanic_m)
        ).reshape(shape)
        sea = sea_floor_with_volcanoes(
            points, planet_m, parent.volcanoes, floor_only.ravel()
        ).reshape(shape)
        elevation = np.where(land, elevation + sharp, elevation)
        # Opt-in volcanic islands rise from the sea floor beyond the authored coast.
        islands = inside & ~land & (sea > 0)
        land = land | islands
        # Lava and ash cover summits. An island's cone rises from the sea floor,
        # so its summit share is its height above the sea, not above that floor.
        above = np.where(islands, sea, sharp)
        volcanic = np.where(land, np.clip((above - 300.0) / 2200.0, 0.0, 1.0) ** 2, 0.0)
    else:
        islands = np.zeros(shape, dtype=bool)
    wonders = parent.wonders
    floors = parent.crater_floor_m
    if floors is not None and np.any(floors != 0):
        # Tiles carry the ground without wonders (ADR-0097): level crater floors
        # as the planet did before drawing the craters on top.
        elevation = np.where(
            land, elevation + parent.sample(points, floors).reshape(shape), elevation
        )
    if wonders is not None and len(wonders):
        elevation = np.where(
            land,
            elevation + wonder_relief(points, planet_m, wonders, finest_m).reshape(shape),
            elevation,
        )
    basins = np.zeros(shape)
    if lakes is not None and len(lakes.xyz):
        dug = land & ~islands & inside
        basins[dug] = basin_depth(
            points[dug.ravel()], lakes, planet_m,
            stage_seed(parent.settings.seed, SMALL_LAKE_STAGE), elevation[dug],
        )
        elevation = elevation - basins
    elevation = np.where(land, np.maximum(elevation, 1.0), np.minimum(sea, -5.0))
    elevation = np.where(islands, sea, elevation)
    elevation = np.where(inside, elevation, np.nan)
    return WindowRelief(elevation, blended, land, drawn, islands, volcanic, basins)


@dataclass(frozen=True)
class WindowWaters:
    """Drainage, lakes and ponds on a window's cells."""

    flow: WindowFlow  # routed through open lakes, ending in closed ones
    lakes: B  # parent lakes standing on the relief
    salt: B  # closed parent lakes
    ponds: B  # hollows of the drawn relief that hold water or a playa
    spills: B  # ponds that overflow
    depth: F64  # how far ground lies below its hollow's spill level
    level: F64  # the parent's lake level at each cell
    edge: F64  # how far below its spill level a pond's water starts
    courses: B  # cells on drawn rivers (ADR-0183), drawn whatever the threshold


def course_carve(
    parent: RegionalParent,
    cells: GridCells,
    elevation: F64,
    held: B,
    relief_points: F64,
) -> tuple[F64, CoursePaths | None]:
    """``elevation`` with the parent's drawn rivers carved for routing, and their cells.

    The courses are traced over the cells where the window's relief shows them
    (``relief_points``, carried into the planet's relief as tiles trace them) and
    held as on the planet (``CoursePaths.hold``): each course cell at most
    COURSE_STEP_M times the cell size over the planet's spacing below its lowest
    neighbour of ``held`` ground off every course and below the cell before it, so
    the routed course falls no faster than the planet holds it (0.1 m per cell made a
    level-3 window's course fall 1.5 m/km and lie at the land floor). Cells off
    ``held`` (sea, lakes, beyond the routing reach) are fixed; where a course leaves
    across the reach it stays above nothing there. Only routing sees the carve: the
    tiles already hold the course's valley. None without courses on the cells.
    """
    planet = parent.mesh if parent.planet_mesh is None else parent.planet_mesh
    outside = ~np.isfinite(elevation)
    courses = (
        None if parent.courses is None
        else course_sequences(
            parent.courses, planet, cells.ptr, cells.nbr, parent.on_planet(relief_points),
            cells.cell_m, ~held, open_rim=outside,
        )
    )
    if courses is None:
        return elevation, None
    carved = courses.hold_on(
        cells.ptr, cells.nbr, np.nan_to_num(elevation, nan=0.0), ~held,
        COURSE_STEP_M * cells.cell_m / planet.spacing_m,
    )
    return np.where(outside, elevation, carved), courses


def outlet_walls(
    cells: GridCells, z: F64, lakes: B, core: B, courses: CoursePaths, level: F64,
    reach_m: float,
) -> F64:
    """Routed relief ``z`` with each lake a drawn river leaves walled off but where it does.

    A stretch of ``courses`` leaving the parent's lake (``core``) drains the water of
    ``lakes`` nearest its first cell. The tiles' blend left ground beside Glassmere's
    water a few metres below its level 72 km from that river, and the lake ran out
    there and along its shore to the river. Every cell beside that water, off the
    courses and farther than ``reach_m`` from the stretch's first cell, stands at least
    twice LAKE_SHORE_M above the lake's level (its cells' ``level``) in the routed relief:
    above any shore, so lake water does not stand on the wall and reach past it.
    """
    heads = courses.heads
    leaving = np.flatnonzero(heads >= 0)
    leaving = leaving[core[heads[leaving]]]
    if not len(leaving) or not lakes.any():
        return z
    labels, _ = cells.label(lakes, level)
    wet = np.flatnonzero(lakes)
    tree = KDTree(cells.xyz[wet])
    owner = np.repeat(np.arange(cells.size), np.diff(cells.ptr))
    chord = 2 * np.sin(reach_m / cells.planet_m / 2)
    out = z.copy()
    for c in leaving.tolist():
        first = int(courses.nodes[courses.starts[c]])
        near = int(wet[int(tree.query(cells.xyz[first])[1])])
        lake = labels == labels[near]
        shore = np.zeros(cells.size, dtype=bool)
        shore[cells.nbr[lake[owner]]] = True
        shore &= ~lake & ~courses.on_course
        far = np.linalg.norm(cells.xyz - cells.xyz[first], axis=1) > chord
        wall = shore & far
        top = float(level[near]) + 2 * LAKE_SHORE_M
        out[wall] = np.maximum(out[wall], top)
    return out


def course_mouths(cells: GridCells, courses: CoursePaths, inside: B) -> B:
    """Cells beyond the routing reach (off ``inside``) where drawn rivers leave across it:
    the neighbours there of each stretch's last cell."""
    out = np.zeros(cells.size, dtype=bool)
    ends = np.flatnonzero((courses.exits < 0) | ~inside[np.maximum(courses.exits, 0)])
    for c in ends.tolist():
        last = int(courses.nodes[courses.starts[c + 1] - 1])
        around = cells.nbr[cells.ptr[last]:cells.ptr[last + 1]]
        out[around[~inside[around]]] = True
    return out


def up_courses(cells: GridCells, courses: B, lakes: B, reach_m: float) -> B:
    """Cells within ``reach_m`` of a ``courses`` cell lying farther than that from
    every ``lakes`` cell."""
    out = np.zeros(cells.size, dtype=bool)
    on = np.flatnonzero(courses)
    if not len(on):
        return out
    chord = 2 * np.sin(reach_m / cells.planet_m / 2)
    if lakes.any():
        near = np.asarray(KDTree(cells.xyz[lakes]).query(
            cells.xyz[on], distance_upper_bound=chord, workers=-1
        )[0])
        on = on[~np.isfinite(near)]
    if not len(on):
        return out
    found = np.asarray(KDTree(cells.xyz[on]).query(
        cells.xyz, distance_upper_bound=chord, workers=-1
    )[0])
    return np.isfinite(found)


def window_waters(
    parent: RegionalParent,
    centre: tuple[float, float],
    reach_m: float,
    cells: GridCells,
    ground: WindowRelief,
    inside: B,
    river_km2: float,
    spacing_m: float,
    climate: LocalClimate | None,
    relief_points: F64,
) -> WindowWaters:
    """Drainage, lakes and ponds on ``cells`` within ``reach_m`` of ``centre`` (``inside``).

    ``relief_points`` are where the window's relief shows each cell (its
    ``ReliefWarp``): the planet's lakes are found there, where the tiles hold
    them, not at the cells themselves.
    """
    land = ground.land
    cover, level, closed = parent.lakes_at(relief_points, level_finest_m(spacing_m))
    core = cover > LAKE_CORE_COVER
    # Drawn rivers are carved into the routed relief only (ADR-0183).
    routed, held = course_carve(
        parent, cells, ground.elevation, land & inside & ~core, relief_points
    )
    courses = np.zeros(cells.size, dtype=bool) if held is None else held.on_course
    mouths = None if held is None else course_mouths(cells, held, inside)
    flow = window_flow(parent, centre, reach_m, cells, routed, land, inside, river_km2, mouths)
    # Lakes fill the regional relief up to the parent lake level, so shores
    # follow the fine terrain (and a crater's sharp trough) instead of the
    # coarse parent mesh. They reach no farther up a drawn river's valley than
    # LAKE_COURSE_SPACINGS from the parent's lake.
    up = up_courses(cells, courses, core, LAKE_COURSE_SPACINGS * spacing_m) & ~core
    source = lake_water(
        cells, flow.z, land & inside & ~up, lake_brims(flow, core, level), core,
        cover > 0, level,
    )
    if held is not None:
        # A lake a drawn river leaves drains into it alone.
        walled = outlet_walls(
            cells, routed, source >= 0, core, held, np.where(source >= 0, level[source], level),
            LAKE_COURSE_SPACINGS * spacing_m,
        )
        if np.any(walled > routed):
            # The walls hold the water in: with them as its shore, the lake no longer
            # reaches the valleys it ran out by (a thin arm 400 km round Glassmere at
            # 50,000 nodes).
            routed = walled
            flow = window_flow(
                parent, centre, reach_m, cells, routed, land, inside, river_km2, mouths
            )
            source = lake_water(
                cells, flow.z, land & inside & ~up, lake_brims(flow, core, level), core,
                cover > 0, level,
            )
    lakes = source >= 0
    level = np.where(lakes, level[source], level)
    salt = lakes & closed[source]
    # Hollows of the tiles' blend are filled plains; only the relief drawn on
    # top of the tiles holds ponds (``drawn_hollows``). The tiles' relief takes
    # the carve too, so a course's carve holds no pond.
    carve = np.nan_to_num(routed - ground.elevation, nan=0.0)
    tiles_z = np.where(land, np.maximum(ground.blended, 1.0) + carve, flow.z)
    flow, depth = lake_flow(flow, lakes, salt, level, tiles_z)
    # Deep hollows (crater troughs, chasm floors, calderas) hold water or a
    # playa, and rivers end there; rivers cross the others on a filled flat.
    # Basins dug for lakes below the planet mesh fill to their spill level.
    ponds, spills, edge = window_ponds(
        flow, depth, land & inside & ~lakes, climate, ground.basins > 0
    )
    return WindowWaters(flow, lakes, salt, ponds, spills, depth, level, edge, courses)


@dataclass(frozen=True)
class WaterCells:
    """Cells under standing water or a playa bed, and how high each holds it."""

    cells: GridCells
    lake: B  # lakes: parent lakes, and ponds that overflow or are wet enough
    salt: B  # lake cells of closed salt lakes
    playa: B  # dry closed basins' ephemeral lake beds
    top_m: F64  # at lake and playa cells: ground up to this height is water or bed

    def at(self, points: F64, elevation: F64, ground: B) -> tuple[B, B, B]:
        """Lakes, salt lakes and playas at ``points`` (shaped like ``ground``).

        A point is water, or a playa bed, where the nearest wet cell lies within
        a cell spacing and the point's ground is no higher than that cell's top,
        so shores follow the points' own relief.
        """
        shape = ground.shape
        wet = np.flatnonzero(self.lake | self.playa)
        found = [np.zeros(shape, dtype=bool) for _ in range(3)]
        at = np.flatnonzero(ground.ravel())
        if not len(wet) or not len(at):
            return found[0], found[1], found[2]
        chord, near = KDTree(self.cells.xyz[wet]).query(points[at], workers=-1)
        cell = wet[np.asarray(near, dtype=np.intp)]
        held = (np.asarray(chord) * self.cells.planet_m <= self.cells.cell_m) & (
            elevation.ravel()[at] <= self.top_m[cell]
        )
        for out, kind in zip(found, (self.lake, self.salt, self.playa), strict=True):
            out.ravel()[at[held & kind[cell]]] = True
        return found[0], found[1], found[2]


@dataclass(frozen=True)
class WindowHydrology:
    """A window's waters on the world's cells, and its rivers as lines in its pixels."""

    cells: GridCells
    waters: WindowWaters
    network: RiverNetwork  # lines in the window's pixel units
    drawn: WaterCells  # the cells whose water the window draws


def window_hydrology(
    parent: RegionalParent,
    grid: TileGrid,
    tiles: dict[int, TileSurface],
    relief: ReliefWarp,
    coast: Coastline,
    centre: tuple[float, float],
    radius_m: float,
    reach_m: float,
    pixel_m: float,
    river_km2: float,
    spacing_m: float,
    lakes: LakeSites | None = None,
) -> WindowHydrology:
    """Rivers, lakes and ponds within ``reach_m`` of ``centre``, on cells fixed to the sphere.

    A window's own pixels lie where its centre puts them, and steepest descent
    across gentle ground follows the cells it runs on: windows routed on their
    own pixels put 1-8 % of their river pixels apart. The cells here belong to
    the planet (``WorldGrid``, the size of the ladder nearest the window's
    pixels), so windows that share a cell size work out the same drainage,
    lakes and ponds wherever they overlap, and bends are fixed to the cells'
    marks (``river_network``). Rivers come back as lines in the window's pixels
    (``radius_m`` and ``pixel_m``), lakes as cells the window draws from.
    """
    planet_m = parent.mesh.radius_m
    world = WorldGrid.for_pixels(
        pixel_m, planet_m, stage_seed(parent.settings.seed, ROUTE_GRID_STAGE)
    )
    middle = inverse_aeqd(np.zeros(1), np.zeros(1), *centre, planet_m)[0]
    # A ring of cells beyond the reach holds the routing rim's walls.
    cells = world.disc(middle, reach_m + WALL_CELLS * world.cell_m)
    inside = cells.xyz @ middle >= np.cos(reach_m / planet_m)
    ground = window_relief(
        parent, grid, tiles, relief, coast, cells.xyz, inside,
        window_finest_m(spacing_m, world.cell_m), lakes,
    )
    climate = None
    if ground.land.any():
        # Only hollows need the climate, to tell which overflow; the rest stays 0.
        at = ground.land
        found = regional_climate(parent, cells.xyz[at], ground.elevation[at], at[at])
        if found is not None:
            precipitation, pet = np.zeros(cells.size), np.zeros(cells.size)
            precipitation[at], pet[at] = found.precipitation_mm, found.pet_mm
            unused = np.zeros(cells.size)
            climate = LocalClimate(unused, unused, precipitation, pet)
    waters = window_waters(
        parent, centre, reach_m, cells, ground, inside, river_km2, spacing_m, climate,
        relief(cells.xyz, planet_m),
    )
    flow, depth = waters.flow, waters.depth
    # Closed ponds hold lakes where it is wet enough and playas where it is dry.
    # A wet or overflowing basin fills to its spill level; a dry closed one
    # keeps only an ephemeral lake bed in its lowest part, flat and bright (a
    # playa or salar).
    dry = np.zeros(cells.size, dtype=bool)
    if climate is not None:
        dry = climate.precipitation_mm / np.maximum(climate.pet_mm, 1.0) < POND_LAKE_ARIDITY
    spill = flow.z + depth
    closed = waters.ponds & ~waters.spills
    floor = playa_floor(cells, closed, depth)
    playa = closed & dry & (depth >= floor)
    lake = waters.lakes | (waters.ponds & (waters.spills | ~dry))
    salt = waters.salt | (closed & ~dry)
    top = np.full(cells.size, -np.inf)
    top[waters.lakes] = waters.level[waters.lakes] + LAKE_SHORE_M
    held = waters.ponds & lake
    top[held] = spill[held] - waters.edge[held]
    top[playa] = spill[playa] - np.maximum(floor[playa], waters.edge[playa])
    x, y = forward_aeqd(cells.xyz, *centre, planet_m).T
    marks = cell_marks(cells.rank, parent.settings.seed + RIVER_MARK_SEED)
    network = river_network(
        flow, waters.lakes | waters.ponds, river_km2,
        np.stack(((x + radius_m) / pixel_m, (radius_m - y) / pixel_m), axis=1), pixel_m, marks,
        authored=waters.courses,
    )
    return WindowHydrology(cells, waters, network, WaterCells(cells, lake, salt, playa, top))


def window_ice(
    parent: RegionalParent, points: F64, elevation: F64, land: B, pixel_m: float, spacing_m: float
) -> tuple[F64 | None, F64 | None]:
    """Ice-sheet surface (NaN off the ice) and mass balance of a window, or Nones.

    The planet's ice rests on the window's bed smoothed over the planet's mesh
    spacing: thick ice does not follow small bed relief. Its margin is refined
    down to the level's detail, like lake outlines.
    """
    found = parent.ice_at(points, level_finest_m(spacing_m))
    if found is None:
        return None, None
    shape = elevation.shape
    margin, thickness, balance = (v.reshape(shape) for v in found)
    if not np.any(land & (margin > 0)):
        return None, None
    mesh = parent.mesh if parent.planet_mesh is None else parent.planet_mesh
    sigma = ICE_SMOOTHING_SPACINGS * mesh.spacing_m / pixel_m
    bed = np.where(land, np.nan_to_num(elevation, nan=0.0), 0.0)
    waves = ice_undulation(
        points, mesh.radius_m, max(2 * pixel_m, ICE_UNDULATION_FINEST_M)
    ).reshape(shape)
    on_ice, surface = ice_surface(
        margin, thickness, bed, partial(_wide_blur, sigma=sigma), waves
    )
    return np.where(land & on_ice, surface, np.nan), balance


def _wide_blur(values: F64, sigma: float) -> F64:
    """Gaussian blur that stays cheap for sigmas of hundreds of pixels."""
    step = max(1, int(sigma / 4))
    if step == 1:
        return gaussian_filter(values, sigma, mode="nearest")
    coarse = gaussian_filter(values[::step, ::step], sigma / step, mode="nearest")
    rows, columns = values.shape
    # Coarse sample k lies on fine pixel k * step.
    r = np.clip(np.arange(rows) / step, 0, (rows - 1) // step)
    c = np.clip(np.arange(columns) / step, 0, (columns - 1) // step)
    return map_coordinates(coarse, np.meshgrid(r, c, indexing="ij"), order=1, mode="nearest")


def window_ponds(
    flow: WindowFlow, depth: F64, ground: B, climate: LocalClimate | None, dug: B | None = None
) -> tuple[B, B, F64]:
    """Cells of closed hollows that hold water or a playa, those that overflow, and
    how far below the spill level each one's water starts.

    ``depth`` is how far ``ground`` lies below its hollow's spill level. Each
    hollow gathers the runoff and sediment of its catchment, the drainage area
    where it spills, at the Budyko runoff of the climate over the hollow
    (MEAN_RUNOFF_M_YR without a climate). It overflows when that water exceeds
    what its area at the
    spill level evaporates (open-water PET less precipitation), so its river
    runs on. An overflowing hollow that the river's sediment fills within
    HOLLOW_AGE_YR is a plain the river crosses, not a lake, such as a shallow
    crater on a big river's course. Cells deeper than POND_DEPTH_M in the
    remaining hollows hold water or a playa: crater troughs, chasm floors and
    calderas, deep for their catchments. ``depth`` measures only hollows drawn
    on the tiles (``drawn_hollows``).

    Hollows that hold a basin of a lake below the planet mesh (``dug``) fill to
    within LAKE_EDGE_M of their spill level and keep their water, as glacial and
    thermokarst lakes outlast the Holocene's sediment.
    """
    labels, count = flow.cells.label(ground & (depth > 0))
    edge = np.full(flow.cells.size, POND_DEPTH_M)
    if not count:
        ponds = ground & (depth > edge)
        return ponds, np.zeros_like(ponds), edge
    ids = np.arange(1, count + 1)
    young = np.zeros(count + 1, dtype=bool)
    if dug is not None:
        young[1:] = np.asarray(maximum(dug & (labels > 0), labels, ids), dtype=bool)
    edge = np.where(young[labels], LAKE_EDGE_M, POND_DEPTH_M)
    ponds = ground & (depth > edge)
    cell_m2 = flow.cells.area_m2
    volume = np.asarray(sum_labels(depth * cell_m2, labels, ids), dtype=np.float64)
    catchment = np.asarray(maximum(flow.area_m2, labels, ids), dtype=np.float64)
    evaporation = np.zeros(count)
    runoff_m = np.full(count, MEAN_RUNOFF_M_YR)
    if climate is not None:
        net_m = np.maximum(climate.pet_mm - climate.precipitation_mm, 0.0) / 1000
        evaporation = np.asarray(sum_labels(net_m * cell_m2, labels, ids), dtype=np.float64)
        # Each hollow's catchment yields the runoff of the climate around it.
        local_m = budyko_runoff(climate.precipitation_mm, climate.pet_mm).ravel() / 1000
        runoff_m = np.asarray(mean(local_m, labels, ids), dtype=np.float64)
    spills = np.zeros(count + 1, dtype=bool)
    spills[1:] = catchment * runoff_m > evaporation
    alluvial = np.zeros(count + 1, dtype=bool)
    alluvial[1:] = (
        spills[1:] & ~young[1:] & (volume < catchment * SEDIMENT_YIELD_M_YR * HOLLOW_AGE_YR)
    )
    ponds = ponds & ~alluvial[labels]
    return ponds, ponds & spills[labels], edge


def playa_floor(cells: GridCells, ponds: B, depth: F64) -> F64:
    """How deep in each closed basin its ephemeral lake bed starts (inf off the basins).

    The bed is the lowest part of the basin: PLAYA_SHARE of its depth, within
    PLAYA_MIN_M to PLAYA_MAX_M, above its deepest point.
    """
    floor = np.full(cells.size, np.inf)
    labels, count = cells.label(ponds)
    if not count:
        return floor
    deepest = np.zeros(count + 1)
    deepest[1:] = np.asarray(maximum(depth, labels, np.arange(1, count + 1)), dtype=np.float64)
    bed = np.clip(PLAYA_SHARE * deepest, PLAYA_MIN_M, PLAYA_MAX_M)
    floor[ponds] = (deepest - bed)[labels[ponds]]
    return floor


@dataclass(frozen=True)
class WindowRunoff:
    """Runoff of a window's cells in the present climate relative to the planet's mean, and
    its inflows' share; maps draw rivers by it (tiles erode by ``runoff_weight``).
    """

    weight: F64  # per cell: the present climate's runoff over the planet's land mean
    inflow_m2: F64  # runoff-weighted drainage entering at each cell from beyond the reach
    mean_m_yr: float  # the planet's land mean runoff, which the weights scale


@dataclass(frozen=True)
class WindowFlow:
    """Drainage routed on a window's cells."""

    cells: GridCells
    z: F64  # routed relief: elevation within the routing reach, walls beyond it
    outlet: B  # sea and the cells beyond the reach
    receiver: NDArray[np.int64]  # cell indices, -1 at outlets
    area_m2: F64  # drainage area, with the water entering from beyond the reach
    filled: F64  # relief with closed depressions filled to their spill level
    links: tuple[tuple[int, int], ...]  # splitting rivers: (split cell, branch cell)
    inflow_m2: F64  # drainage area entering at each cell from beyond the reach
    runoff: WindowRunoff | None = None  # how much each cell and inflow runs off

    @classmethod
    def route(
        cls,
        cells: GridCells,
        z: F64,
        outlet: B,
        inflow_m2: F64,
        links: tuple[tuple[int, int], ...] = (),
        runoff: WindowRunoff | None = None,
    ) -> WindowFlow:
        receiver, area, filled = graph_flow(
            cells.ptr, cells.nbr, cells.step_m, cells.rank, cells.area_m2, z, outlet, inflow_m2
        )
        return cls(cells, z, outlet, receiver, area, filled, links, inflow_m2, runoff)

    def rerouted(self, z: F64, outlet: B) -> WindowFlow:
        """The same water routed over other relief and outlets."""
        return WindowFlow.route(self.cells, z, outlet, self.inflow_m2, self.links, self.runoff)

    def mean_runoff_m_yr(self) -> float:
        """The runoff (m/yr) that ``runoff_area_m2`` turns into water; MEAN_RUNOFF_M_YR without
        a climate.
        """
        return MEAN_RUNOFF_M_YR if self.runoff is None else self.runoff.mean_m_yr

    def runoff_area_m2(self) -> F64:
        """Drainage area weighted by the runoff where it fell (``area_m2`` without a climate)."""
        if self.runoff is None:
            return self.area_m2
        source = self.cells.area_m2 * self.runoff.weight + self.runoff.inflow_m2
        order = downstream_order(self.receiver, self.outlet)
        return accumulate(order, self.receiver, self.outlet, source)


def window_flow(
    parent: RegionalParent,
    centre: tuple[float, float],
    reach_m: float,
    cells: GridCells,
    elevation: F64,
    land: B,
    inside: B,
    river_km2: float,
    mouths: B | None = None,
) -> WindowFlow:
    """One drainage network over ``cells`` within ``reach_m`` of ``centre`` (``inside``).

    Parent rivers that cross into that circle bring their upstream area in
    near where they cross (``river_crossings``, ``entry_cells``). Beyond the
    circle the ground is a wall at the highest neighbouring height inside, so
    a rim cell drains along the relief: water leaves only where a valley
    reaches the rim, and a river entering on the rim flows in. Ground at the
    sea floor or at zero beyond the rim drained every rim cell straight out,
    inherited rivers included. Where a river the map draws flows in, one that
    gathers as much water as ``river_km2`` of land at the mean runoff, no water
    leaves (``entry_walls``), nor where its water would leave across the rim
    nearer to where rivers enter than to where they leave (``sealed_entries``).
    Drawn rivers leave at their ``mouths`` (``course_mouths``; None: none), which
    count as exits wherever the parent's routing crosses the rim.
    """
    planet_m = parent.mesh.radius_m
    ground = np.where(inside, np.nan_to_num(elevation, nan=0.0), -np.inf)
    wall = cells.neighbour_max(ground)
    z = np.where(inside, ground, np.where(np.isfinite(wall), wall, 0.0))
    outlet = ~inside | ~land
    inflow = np.zeros(cells.size)
    runoff_inflow = np.zeros(cells.size)
    entries, area, runoff_area = river_crossings(parent, centre, reach_m)
    seal: tuple[NDArray[np.intp], F64, F64, float] | None = None
    if len(area):
        spread_m = max(parent.mesh.spacing_m, 2 * cells.cell_m)
        entry_xyz = inverse_aeqd(entries[:, 0], entries[:, 1], *centre, planet_m)
        exits, _, out_runoff_area = river_crossings(parent, centre, reach_m, outward=True)
        exit_xyz = inverse_aeqd(exits[:, 0], exits[:, 1], *centre, planet_m)
        big = runoff_area >= river_km2 * 1e6
        exit_xyz = exit_xyz[out_runoff_area >= river_km2 * 1e6]
        if mouths is not None:
            # The planet's routing may leave a node of a course out and cross the rim
            # away from the course, so the course's own mouth counts as an exit too:
            # walled or sealed as beside an entry, the rim there would hold the course
            # back to fill behind it.
            exit_xyz = np.vstack((exit_xyz, cells.xyz[mouths]))
        walls = entry_walls(cells, entry_xyz[big], exit_xyz, inside, spread_m)
        z = np.where(walls, float(ground.max()) + ENTRY_WALL_M, z)
        dry = WindowFlow.route(cells, z, outlet, np.zeros(cells.size))
        target = entry_cells(
            cells, entry_xyz, downstream_steps(dry.receiver), inside & land, spread_m
        )
        entered = target >= 0
        np.add.at(inflow, target[entered], area[entered])
        np.add.at(runoff_inflow, target[entered], runoff_area[entered])
        seal = (target[entered & big], entry_xyz[big], exit_xyz, spread_m)
    # A splitting river's branch starts with its share of the river's water.
    links: list[tuple[int, int]] = []
    forks = None if parent.wonders is None else parent.wonders.forks
    if forks is not None and len(forks):
        tree = KDTree(cells.xyz)
        # A branch runs off as the river does at the parent node nearest its split.
        split = np.atleast_1d(KDTree(parent.mesh.xyz).query(forks.split_xyz)[1])
        wetness = parent.present_area_m2() / np.maximum(parent.area_m2, 1.0)
        for a, b, carried, node in zip(
            forks.split_xyz, forks.branch_xyz, forks.area_m2, split, strict=True
        ):
            (gap_a, at_a), (gap_b, at_b) = tree.query(a), tree.query(b)
            if max(float(gap_a), float(gap_b)) * planet_m <= cells.cell_m:
                inflow[int(at_b)] += carried
                runoff_inflow[int(at_b)] += carried * float(wetness[int(node)])
                links.append((int(at_a), int(at_b)))
    runoff = None
    if parent.present_weight is not None:
        if parent.mean_runoff_mm is None:
            raise ValueError("A parent with a present climate needs the land's mean runoff.")
        weight = np.maximum(parent.sample(cells.xyz, parent.present_weight), 0.0)
        runoff = WindowRunoff(weight, runoff_inflow, parent.mean_runoff_mm / 1000)
    flow = WindowFlow.route(cells, z, outlet, inflow, tuple(links), runoff)
    if seal is not None and len(seal[0]):
        sources, entering, leaving, spread_m = seal
        flow = sealed_entries(
            flow, sources, inside, entering, leaving, spread_m,
            float(ground.max()) + ENTRY_WALL_M,
        )
    return flow


def sealed_entries(
    flow: WindowFlow,
    sources: NDArray[np.intp],
    inside: B,
    entries: F64,
    exits: F64,
    spread_m: float,
    height_m: float,
) -> WindowFlow:
    """``flow`` with the rim closed where inherited rivers would leave beside their entry.

    Entry walls reach ``spread_m`` from where a river crosses in, but the
    window's relief can carry the river's own valley out across the rim further
    on: on a flat basin plain a 28,000 km² river entered, filled its channel
    up to a sill 2 m high and left again a kilometre along the rim, so the map
    drew a tributary where its neighbour drew the river. Where water entering at
    ``sources`` leaves across the rim (at a cell ``inside`` is false for) nearer
    one of the ``entries`` than any of the ``exits`` (unit vectors), the rim
    within ``spread_m`` of that cell is raised to ``height_m`` and the water
    routed again, up to ENTRY_SEAL_PASSES times, the stretch closed doubling
    each time: where a river's valley runs along the rim, closing one spacing
    at a time let a local map's 80,000 km² river leak out 2 km from its entry
    after four passes. Water reaching the sea inside the rim is left alone.
    """
    cells = flow.cells
    leaving = nearest_distance(cells, exits) if len(exits) else np.full(cells.size, np.inf)
    closable = ~inside & (nearest_distance(cells, entries) < leaving)
    for k in range(ENTRY_SEAL_PASSES):
        ends = downstream_ends(flow.receiver)[sources]
        leaks = np.unique(ends[closable[ends]])
        if not len(leaks):
            break
        near = closable & (nearest_distance(cells, cells.xyz[leaks]) <= spread_m * 2**k)
        flow = flow.rerouted(np.where(near, height_m, flow.z), flow.outlet)
    return flow


def river_crossings(
    parent: RegionalParent,
    centre: tuple[float, float],
    radius_m: float,
    *,
    outward: bool = False,
) -> tuple[F64, F64, F64]:
    """Where parent rivers cross into a window's routing circle, their area and runoff.

    Every parent river step that crosses into the circle of ``radius_m`` about
    ``centre`` gives its crossing (in metres in the centre's azimuthal
    equidistant plane), its upstream area and that area weighted by the present
    climate's runoff (``RegionalParent.present_area_m2``), so each inherited
    river enters once and nothing enters where rivers leave. The area is what
    the river gathered beyond the node it last passes outside the circle: that
    node's own ground lies about the rim, where the window routes it as far as
    it reaches and beyond which it is hillside, like all ground there that no
    river carries in. A node with no river above it brings nothing. Taken in
    whole, a parent node 160 km across, just beyond one window's rim, entered
    as an 18,000 km² river, where an overlapping window holding that ground
    drained 2,300 km² of it into the same valley, so the two windows continued
    different branches at the confluence below (ADR-0149). With ``outward``,
    the steps that cross out of the circle and all the water they carry.
    """
    mesh = parent.mesh
    planet_m = mesh.radius_m
    middle = inverse_aeqd(np.zeros(1), np.zeros(1), *centre, planet_m)[0]
    distance = planet_m * np.arccos(np.clip(mesh.xyz @ middle, -1, 1))
    step_m = float(mesh.length_m.max())
    nodes = np.flatnonzero(
        parent.land
        & (parent.receiver >= 0)
        & (outward | (distance > radius_m))
        & (distance < radius_m + step_m)
    )
    start = forward_aeqd(mesh.xyz[nodes], *centre, planet_m)
    step = forward_aeqd(mesh.xyz[parent.receiver[nodes]], *centre, planet_m) - start
    # Where each step meets the circle, |start + t step| = radius_m: the first
    # root going in, the second going out.
    a = np.einsum("ij,ij->i", step, step)
    b = np.einsum("ij,ij->i", start, step)
    c = np.einsum("ij,ij->i", start, start) - radius_m**2
    root = b**2 - a * c
    sign = 1.0 if outward else -1.0
    t = (-b + sign * np.sqrt(np.maximum(root, 0.0))) / np.maximum(a, 1e-9)
    crosses = (root >= 0) & (t >= 0) & (t <= 1)
    crossing = start[crosses] + t[crosses, None] * step[crosses]
    upstream = nodes[crosses]
    area, present = parent.area_m2[upstream], parent.present_area_m2()[upstream]
    if outward:
        return crossing, area, present
    # Each node adds its own area to the drainage, weighted by the present runoff.
    own = mesh.area_m2[upstream]
    weight = 1.0 if parent.present_weight is None else parent.present_weight[upstream]
    area, present = area - own, np.maximum(present - own * weight, 0.0)
    river = area > 1e-9 * own  # rounding aside
    return crossing[river], area[river], present[river]


def entry_walls(
    cells: GridCells, entries: F64, exits: F64, inside: B, spread_m: float
) -> B:
    """Cells beyond the rim near where parent rivers cross in, not where they leave.

    ``entries`` and ``exits`` are crossings (unit vectors). A parent river flows
    in at an entry, so beyond the rim lies its valley upstream, rising away
    from the window. Water does not leave there: a hollow that a river enters
    fills and spills onward, not back out past the river's entry. Tile
    blending can leave the window's relief a few metres off the parent's
    within one parent spacing (``spread_m``) of where it puts the river; a rim
    draining there sent a province window's 160,000 km2 river straight back
    out. The rim stays open nearer an exit than an entry, so a river crossing a
    window smaller than the parent's spacing still leaves where it should.
    """
    if not len(entries):
        return np.zeros_like(inside)
    entering = nearest_distance(cells, entries)
    leaving = nearest_distance(cells, exits) if len(exits) else np.full(cells.size, np.inf)
    return ~inside & (entering <= spread_m) & (entering < leaving)


def nearest_distance(cells: GridCells, points: F64) -> F64:
    """Distance (metres) from each cell's node to the nearest of ``points``."""
    chord = np.asarray(KDTree(points).query(cells.xyz, workers=-1)[0], dtype=np.float64)
    return 2 * cells.planet_m * np.arcsin(np.minimum(chord / 2, 1.0))


def downstream_ends(receiver: NDArray[np.int64]) -> NDArray[np.int64]:
    """The outlet each cell's water reaches (itself at outlets)."""
    jump = np.where(receiver >= 0, receiver, np.arange(len(receiver)))
    while not np.array_equal(jump[jump], jump):
        jump = jump[jump]
    return jump


def downstream_steps(receiver: NDArray[np.int64]) -> NDArray[np.int64]:
    """How many steps water takes from each cell to an outlet (0 at outlets)."""
    jump = np.where(receiver >= 0, receiver, np.arange(len(receiver)))
    steps = (receiver >= 0).astype(np.int64)
    # Pointer doubling: each pass doubles the stretch of path each cell has counted.
    while not np.array_equal(jump[jump], jump):
        steps = steps + steps[jump]
        jump = jump[jump]
    return steps


def entry_cells(
    cells: GridCells, entries: F64, reach: NDArray[np.int64], ground: B, spread_m: float
) -> NDArray[np.intp]:
    """Cells where inherited rivers enter a window (-1: they reach its sea).

    A parent places its rivers only to within its spacing (``spread_m``), and
    the window's finer relief can put the valley a little to one side. A river
    enters at its crossing if the window's water runs inward from there for at
    least ``spread_m`` (``reach``, in steps of about a cell). Otherwise it
    enters at the nearest ``ground`` cell within ``spread_m`` where the water
    does, or failing that where it runs furthest, so it joins the window's own
    valley instead of leaving down a side valley at once. With no ground that
    near, the river has reached the sea.
    """
    targets = np.full(len(entries), -1, dtype=np.intp)
    if not len(entries):
        return targets
    steps = spread_m / cells.cell_m
    tree = KDTree(cells.xyz)
    chord = 2 * np.sin(spread_m / cells.planet_m / 2)
    for k, point in enumerate(entries):
        near = np.asarray(tree.query_ball_point(point, chord), dtype=np.intp)
        near = near[ground[near]]
        if not len(near):
            continue
        gap = np.linalg.norm(cells.xyz[near] - point, axis=1)
        runs = reach[near]
        inward = runs >= steps
        best = (
            np.argmin(np.where(inward, gap, np.inf))
            if inward.any()
            else np.lexsort((gap, -runs))[0]
        )
        targets[k] = int(near[best])
    return targets


def lake_brims(flow: WindowFlow, core: B, level: F64) -> F64:
    """How high water can stand on each cell before it runs off: ``flow.filled``, but the
    basin of a lake (``core``) fills to that lake's ``level`` only. What a salt lake
    gathers leaves by the air; filled to its rim, its basin would hold the water of any
    higher lake whose way out leads into it."""
    z = np.where(core, np.maximum(flow.z, level), flow.z)
    return priority_flood(z, flow.outlet | core, flow.cells.ptr, flow.cells.nbr, 0.0)[0]


def lake_water(
    cells: GridCells, z: F64, land: B, brims: F64, core: B, outline: B, level: F64
) -> NDArray[np.int64]:
    """Parent lakes as water standing on the regional relief at the lake level: for each
    cell a core cell of the lake that covers it, -1 where there is no water.

    Water covers ground up to ``level`` (plus LAKE_SHORE_M) that is connected to
    a lake's ``core`` (where the tiles hold the parent lake). Within the parent's
    lake ``outline`` (cover > 0) the parent's level holds the water; beyond it the
    ground must lie in a basin that spills no lower than the level (``lake_brims``),
    so water does not run out down the outlet valley. Inside the outline the window's
    routing is not asked: the basin's spill there depends on how far the window routes,
    and a window whose reach cuts a lake's bed below its level would drop a lake
    that another window of the same ground draws. Shores are contours of the
    fine relief, not of the parent's lake cover, which is linear, so straight,
    inside each parent triangle.

    A lake spreads at its own level only. ``level`` is the nearest lake's at each cell,
    and low ground beside a salt lake that lay nearer to a lake 55 m higher once took
    that lake's level: the water it held there cut an outlet through the divide, and a
    great river drained through it into the salt lake. Every lake takes its own outline
    first; the hollows beyond go to the lower lake.
    """
    source = np.full(cells.size, -1, dtype=np.int64)
    wet = np.flatnonzero(core & land & (z <= level + LAKE_SHORE_M))
    source[wet] = wet
    for hollows in (False, True):
        wet = wet[np.lexsort((cells.rank[wet], level[source[wet]]))]
        spread_lakes(
            source, wet, z, brims, land, level, outline, LAKE_SHORE_M, hollows,
            cells.ptr, cells.nbr,
        )
        wet = np.flatnonzero(source >= 0)
    return source


def lake_flow(
    flow: WindowFlow, lakes: B, closed: B, level: F64, tiles: F64 | None = None
) -> tuple[WindowFlow, F64]:
    """Drainage with the window's lakes, and the depth of its closed depressions.

    Routing fills each depression up to wherever the window lets it spill. For
    a lake's basin that can lie above the lake's level, so depressions are
    measured with every lake as a sink: the ground between a lake and its
    basin's spill is no pond. Depressions of the tiles' blend count as filled
    (``drawn_hollows``; ``tiles`` is the routed relief without what the window
    draws on the tiles, None: every depression counts). Closed lakes are where
    their basin's water ends. Rivers route through open lakes, so outflows keep
    their upstream area, over an outflow lowered to the lake's level
    (``lake_outflows``).
    """
    sinks = flow.outlet | lakes
    depth = drawn_hollows(flow.cells, flow.z, sinks, tiles)
    if not lakes.any():
        return flow, depth
    inward = WindowFlow.route(flow.cells, flow.z, sinks, np.zeros(flow.cells.size)).receiver
    ends = flow.outlet | (lakes & closed)
    # An open lake above a closed one runs into it, not over the rim of its basin.
    ending = flow.rerouted(flow.z, ends) if np.any(lakes & closed) else flow
    routed = lake_outflows(ending, inward, lakes & ~closed, level)
    return flow.rerouted(routed, ends), depth


def drawn_hollows(cells: GridCells, z: F64, sinks: B, tiles: F64 | None) -> F64:
    """How far ground lies below where its hollow spills, in hollows drawn on the tiles.

    Every tile fills its depressions as it erodes, so a hollow in the tiles'
    blend is one that blending closed: overlapping tiles drain a plain through
    valleys a few kilometres apart, and their weighted mean half fills each
    valley with the other tile's flank, so the blend's sill stands above both
    tiles' plains. Like the tiles' own hollows, sediment fills these, and rivers
    cross them on the fill. Only relief the window draws on top of the tiles
    (craters, chasm floors, calderas, volcanoes damming a valley) holds hollows:
    their depth is measured over the tiles' blend with its hollows filled.
    ``tiles`` is ``z`` without that relief (None: ``z`` is all drawn).
    """
    no_inflow = np.zeros(cells.size)

    def filled(surface: F64) -> F64:
        return WindowFlow.route(cells, surface, sinks, no_inflow).filled

    if tiles is not None:
        z = z + filled(tiles) - tiles
    return filled(z) - z


def lake_outflows(flow: WindowFlow, inward: NDArray[np.int64], lakes: B, level: F64) -> F64:
    """Routed relief with each lake's outflow lowered to the lake's level.

    A lake's routed path out, from its last-filled cell, may cross the filled
    basin to a pour point above the lake's level, where the tiles do not hold
    the parent's outflow. Drainage would then cross that flat towards the pour
    point instead of entering the lake. The outflow is lowered to the level
    along the basin's floor from the lake up to the pour point (``inward``,
    receivers with every lake a sink, leads down that floor into the lake),
    then along the routed path until the filled relief is down to the lake's
    shore. The basin then drains into the lake and the lake out over the pour
    point. Only routing uses this relief.
    """
    ids, count = flow.cells.label(lakes, level)
    if not count:
        return flow.z
    relief, filled, outlet = flow.z, flow.filled, flow.outlet
    z = relief.copy()
    # Each lake's lowest filled cell, ties to the lower rank.
    held = np.flatnonzero(ids)
    held = held[np.lexsort((flow.cells.rank[held], filled[held], ids[held]))]
    starts = held[np.r_[True, np.diff(ids[held]) != 0]]
    for lake, start in enumerate(starts.tolist(), start=1):
        top = float(level[start])
        path: list[int] = []
        node = int(flow.receiver[start])
        while node >= 0 and not outlet[node] and filled[node] > top + LAKE_SHORE_M:
            path.append(node)
            node = int(flow.receiver[node])
        if not path:
            continue
        # The pour point is where the path leaves the filled basin.
        crest = int(np.argmin(filled[path] > relief[path]))
        floor: list[int] = []
        node = path[crest - 1] if crest else -1
        while node >= 0 and ids[node] != lake:
            floor.append(node)
            node = int(inward[node])
        # Where the floor does not lead back to this lake, keep the routed path.
        channel = path[crest:] + (floor if node >= 0 else path[:crest])
        z[channel] = np.minimum(z[channel], top)
    return z


@dataclass(frozen=True)
class RiverNetwork:
    """River lines on a flow's cells, in the drawing's pixel units."""

    lines: list[RiverLine]
    links: list[tuple[F64, F64, int]]  # splitting rivers' branches (start, end, end cell)
    discharge: F64  # m^3/s at each cell
    intermittent: B  # cells where the river runs dry part of the year (drawn dashed)


def river_network(
    flow: WindowFlow,
    water: B,
    river_km2: float,
    xy_px: F64,
    pixel_m: float,
    marks: F64 | None = None,
    *,
    authored: B | None = None,
) -> RiverNetwork:
    """The rivers of ``flow`` drawn as lines; rivers end in ``water``.

    A river is drawn where it gathers as much water as ``river_km2`` of land at
    the mean runoff, as the planet's maps choose theirs: dry basins draw few,
    wet ones many. Where its basin runs off so little that a river of its size
    runs dry part of the year (``intermittent``), it is drawn as an intermittent
    river once it drains ``river_km2`` or gathers that much water. ``xy_px``
    places each cell in the drawing, whose pixels are ``pixel_m`` across.
    ``marks`` (0..1 per cell) fix their bends to the place (``meander``); without
    them bends follow the cells' indices. Rivers run from every ``authored`` cell
    (drawn rivers, ADR-0183) whatever their size, dashed where they run dry.
    """
    z, receiver = flow.z, flow.receiver
    # Runoff-weighted drainage: drainage area times runoff over the land's mean.
    gathered = flow.runoff_area_m2()
    mean_m_yr = flow.mean_runoff_m_yr()
    stop = flow.outlet | water
    # The basin's runoff: the mean runoff times its runoff-weighted share.
    dry = runs_dry(flow.area_m2, 1000 * mean_m_yr * gathered / np.maximum(flow.area_m2, 1.0))
    big = (gathered >= river_km2 * 1e6) | (dry & (flow.area_m2 >= river_km2 * 1e6))
    if authored is not None:
        big = big | authored
    major = ~stop & (receiver >= 0) & big
    # Hydraulic geometry: channel width ~4.8 sqrt(Q) m (Leopold and Maddock
    # 1953), meander wavelength ~11 widths; rivers meander on gentle ground. A
    # river's discharge is the runoff its basin gathers, and the river carrying
    # more of it continues at a confluence.
    discharge = gathered * mean_m_yr / 3.156e7
    wavelength = 11 * CHANNEL_WIDTH_PER_ROOT_Q * np.sqrt(discharge) / pixel_m
    xyz = flow.cells.xyz
    target = np.maximum(receiver, 0)
    drop = z - z[target]
    chord = np.linalg.norm(xyz - xyz[target], axis=1)
    run = 2 * flow.cells.planet_m * np.arcsin(np.minimum(chord / 2, 1.0))
    gentle = 1 - np.clip((drop / np.maximum(run, 1.0) - 0.0005) / 0.0025, 0, 1)
    lines, links = river_lines(
        xy_px[:, 0], xy_px[:, 1], receiver, gathered, major, stop,
        meander_px=np.where(gentle > 0.3, wavelength * gentle, 0.0), meander_scale_px=wavelength,
        marks=marks, links=flow.links, rank=flow.cells.rank, stretches=True,
    )
    return RiverNetwork(lines, links, discharge, dry)


def river_widths(discharge: F64, pixel_m: float, pixels: int) -> F64:
    """Drawn river widths (pixels) on an image of ``pixels`` pixels of ``pixel_m``.

    A river is drawn at least as wide as its channel. Narrower ones get a
    visible width tapered by discharge against a fixed reference, not against
    the largest river in the window, so other rivers do not change it.
    """
    channel_px = CHANNEL_WIDTH_PER_ROOT_Q * np.sqrt(discharge) / pixel_m
    shown = (0.4 + 1.6 * np.sqrt(np.clip(discharge / RIVER_DISPLAY_Q_M3_S, 0, 1))) * pixels / 1100
    return np.maximum(channel_px, shown)


def window_rivers(flow: WindowFlow, water: B, river_km2: float, shape: tuple[int, int]) -> F64:
    """River coverage of a flow on raster cells (``GridCells.raster``) of ``shape``."""
    columns = shape[1]
    flat = np.arange(flow.cells.size)
    xy = np.stack((flat % columns + 0.5, flat // columns + 0.5), axis=1).astype(np.float64)
    network = river_network(flow, water, river_km2, xy, flow.cells.cell_m)
    return draw_river_lines(
        network.lines, network.links,
        river_widths(network.discharge, flow.cells.cell_m, shape[0]), shape,
    )


def regional_climate(
    parent: RegionalParent, points: F64, elevation: F64, land: B
) -> LocalClimate | None:
    """Parent climate at each pixel, lapse-corrected to the fine relief."""
    shape = elevation.shape
    z = np.where(land, np.nan_to_num(elevation, nan=0.0), 0.0).ravel()
    temperatures = parent.temperatures_at(points, z)
    if temperatures is None or parent.precipitation_mm is None:
        return None
    temperature, warm = temperatures
    precipitation = np.maximum(parent.sample(points, parent.precipitation_mm), 0.0)
    coast = (
        np.zeros(len(points))
        if parent.coast_m is None
        else np.maximum(parent.sample(points, np.maximum(parent.coast_m, 0.0)), 0.0)
    )
    latitude = np.arcsin(np.clip(points[:, 2], -1, 1))
    pet = potential_evapotranspiration(latitude, temperature, coast)
    growing = (
        None
        if parent.precip_warm_mm is None
        else np.maximum(parent.sample(points, parent.precip_warm_mm), 0.0).reshape(shape)
    )
    return LocalClimate(
        temperature.reshape(shape),
        warm.reshape(shape),
        precipitation.reshape(shape),
        pet.reshape(shape),
        growing,
    )


@cache
def detail_moments(
    seed: int, frequency: float, gain: float, octaves: int
) -> tuple[float, float, float, float]:
    """Mean and spread of display detail noise over the whole sphere, plain and ridged."""
    points = fibonacci_nodes(DETAIL_MEAN_SAMPLES, seed=0, jitter=0.0)
    plain = eroded_fbm(points, np.zeros(len(points)), seed, octaves, frequency, gain, 0.1)
    ridged = eroded_fbm(points, np.ones(len(points)), seed, octaves, frequency, gain, 0.1)
    return float(plain.mean()), float(plain.std()), float(ridged.mean()), float(ridged.std())


def earth_relief(resolved: F64) -> F64:
    """Earth's relief about a mesh spacing, in rms per spacing, at a resolved slope."""
    return REGION_RELIEF_RMS * (1.0 - np.exp(-resolved / REGION_RELIEF_SLOPE))


def erosion_relief(uplift_m_yr: F64, band_m: float) -> F64:
    """How much of ``earth_relief`` ground eroding at ``uplift_m_yr`` has about ``band_m``."""
    rows = np.log(np.array(REGION_RELIEF_BY_RATE))
    saturated, rate, factor = (
        float(np.exp(np.interp(np.log(band_m), rows[:, 0], rows[:, k]))) for k in (1, 2, 3)
    )
    decades = np.maximum(np.log10(rate / np.maximum(uplift_m_yr, REGION_SLOWEST_RATE)), 0.0)
    return saturated / factor**decades


def detail_gain(band_m: float) -> float:
    """Per-octave gain of a band's detail: finer than hillslopes, relief is smooth."""
    return REGION_DETAIL_GAIN * band_m / (band_m + REGION_HILLSLOPE_M)


def band_detail(
    points: F64, ridged: F64, seed: int, planet_m: float, band_m: float, octaves: int
) -> F64:
    """World-anchored detail of one band (``ridged``'s shape), of unit rms in full.

    Its wavelength is REGION_DETAIL_WAVELENGTH spacings of the band. With fewer
    than REGION_DETAIL_OCTAVES ``octaves`` it is exactly the full detail's largest
    octaves, so a finer map draws the coarse relief its region draws.
    """
    frequency = planet_m / (REGION_DETAIL_WAVELENGTH * band_m)
    gain = detail_gain(band_m)
    band_seed = seed + REGION_DETAIL_SEED + round(band_m)
    noise = eroded_fbm(points, ridged.ravel(), band_seed, octaves, frequency, gain, 0.1)
    _, spread, _, ridged_spread = detail_moments(
        band_seed, frequency, gain, REGION_DETAIL_OCTAVES
    )
    mean, _, ridged_mean, _ = detail_moments(band_seed, frequency, gain, octaves)
    share = sum(gain**k for k in range(octaves)) / sum(
        gain**k for k in range(REGION_DETAIL_OCTAVES)
    )
    r = ridged.ravel()
    centred = noise - (mean + (ridged_mean - mean) * r)
    return (share * centred / (spread + (ridged_spread - spread) * r)).reshape(ridged.shape)


def relief_deficit(ground: F64, uplift_m_yr: F64, pixel_m: float, band_m: float) -> F64:
    """The rms height Earth has about a band's spacing that ``ground`` lacks there.

    ``ground`` is split into its Gaussian mean over half the spacing and the rest;
    the mean's slope is the resolved slope, and the rest's rms over a spacing the
    relief the ground already has. Earth's is ``earth_relief`` at that slope and
    ``erosion_relief`` at the ground's uplift.
    """
    sigma = band_m / 2 / pixel_m
    mean = _wide_blur(ground, sigma)
    north, east = (np.asarray(g, dtype=np.float64) for g in np.gradient(mean, pixel_m))
    resolved = _wide_blur(np.hypot(north, east), sigma)
    own = np.sqrt(np.maximum(_wide_blur((ground - mean) ** 2, 2 * sigma), 0.0)) / band_m
    earth = earth_relief(resolved) * erosion_relief(uplift_m_yr, band_m)
    return band_m * np.sqrt(np.maximum(earth**2 - own**2, 0.0))


@dataclass(frozen=True)
class DisplayRough:
    """A window's relief roughened below its mesh, before valleys are carved into it."""

    rough: F64  # beyond the window's disc, held at the nearest height inside it
    amplitude: F64  # how deep display valleys may cut
    tile_slope: F64  # slope of the relief without detail, smoothed over a few pixels


def display_rough(
    elevation_m: F64, land: B, uplift_m_yr: F64, points: F64, pixel_m: float, spacing_m: float,
    seed: int, planet_m: float, bands_m: tuple[float, ...] = (),
) -> DisplayRough:
    """Window relief (NaN beyond its disc) plus ridged detail below the mesh, for display.

    Detail stands in for Earth's relief about the level's mesh spacing and about
    every coarser level's (``bands_m``, the level spacings from the coarsest down to
    ``spacing_m``): each band draws REGION_DETAIL_SCALE of what the window's relief
    lacks of Earth's (``relief_deficit``), more where ``uplift_m_yr`` is faster, and
    the valleys carved into it make up the rest. A coarser level's
    band keeps only its largest octaves, the next band draws the rest. Detail is
    anchored to the world (planet seed, world positions, a zero over the sphere),
    so overlapping windows draw the same hills and a finer map the relief its
    coarser maps draw.
    """
    z = np.nan_to_num(elevation_m, nan=-200.0)
    base = np.where(land, z, 0.0)
    inside = np.isfinite(elevation_m)
    tile_slope = gaussian_filter(np.hypot(*np.gradient(np.where(inside, z, 0.0), pixel_m)), 3.0)
    # Ridged noise creases into sharp lines on high, steep ground.
    ruggedness = 0.15 + 0.85 * np.clip((tile_slope - 0.002) / 0.018, 0, 1)
    ridged = np.clip((base - 300) / 1500, 0, 1) * ruggedness
    # Outside the window circle, hold each pixel at the nearest inside height so
    # the rim is not a base level that every border valley would cut down to.
    nearest = cast(
        NDArray[np.intp],
        distance_transform_edt(~inside, return_distances=False, return_indices=True),
    )
    ground = base[nearest[0], nearest[1]]
    uplift = uplift_m_yr[nearest[0], nearest[1]]
    detail = np.zeros_like(z)
    own = np.zeros_like(z)
    for band_m in bands_m or (spacing_m,):
        octaves = REGION_DETAIL_OCTAVES if band_m <= spacing_m else REGION_COARSE_OCTAVES
        own = relief_deficit(ground, uplift, pixel_m, band_m)
        noise = band_detail(points, ridged, seed, planet_m, band_m, octaves)
        detail += REGION_DETAIL_SCALE * own * noise
    rough = np.where(land, z + detail, z)
    return DisplayRough(rough[nearest[0], nearest[1]], REGION_VALLEY_DEPTH * own, tile_slope)


def valley_cell_m(spacing_m: float) -> float:
    """The cell size display valleys are carved at, a level's whatever its pixels."""
    return spacing_m / REGION_VALLEY_CELLS


def valley_cells(
    routing: GridCells, centre: tuple[float, float], radius_m: float, cell_m: float, seed: int
) -> GridCells:
    """The world's cells of the ladder size nearest ``cell_m`` over a window's disc.

    They are the window's ``routing`` cells when those have that size, and
    otherwise cells of the same world grid, so a window carves the same valleys at
    any pixels.
    """
    planet_m = routing.planet_m
    world = WorldGrid.for_pixels(cell_m, planet_m, stage_seed(seed, ROUTE_GRID_STAGE))
    if world.cell_m == routing.cell_m:
        return routing
    middle = inverse_aeqd(np.zeros(1), np.zeros(1), *centre, planet_m)[0]
    return world.disc(middle, radius_m + WALL_CELLS * world.cell_m)


def display_valleys(
    rough: F64, land: B, cells: GridCells, centre: tuple[float, float], radius_m: float,
    pixel_m: float,
) -> F64:
    """How deep valleys cut a window's rough relief at each pixel (display only).

    A few stream-power steps routed over the rough relief carve it into a
    connected, branching valley network. Routed over the window's pixels,
    steepest descent stepped in eight directions and cut straight grooves at 0,
    45 and 90 degrees down smooth slopes; on the world's routing ``cells`` it
    has no preferred directions. The relief is sampled at the cells, sea and the
    ground beyond the disc hold their height. The incision comes back to the
    pixels from the four nearest cells, or, where each pixel holds two or more
    cells, as the mean of the cells in it: sampled at its centre, it missed valleys
    between centres.
    """
    x, y = forward_aeqd(cells.xyz, *centre, cells.planet_m).T
    row = (radius_m - y) / pixel_m - 0.5
    column = (x + radius_m) / pixel_m - 0.5
    z = map_coordinates(rough, (row, column), order=1, mode="nearest")
    sea = map_coordinates(land.astype(np.float64), (row, column), order=1, mode="nearest") < 0.5
    held = sea | (np.hypot(x, y) > radius_m)
    carved = graph_carve(
        cells.ptr, cells.nbr, cells.step_m, cells.rank, cells.area_m2, z, held,
        REGION_CARVE_ERODIBILITY, 0.5, REGION_CARVE_STEPS,
    )
    incision = np.maximum(z - carved, 0.0)
    pixels = rough.shape[0]
    count = np.zeros(pixels * pixels, dtype=np.intp)
    total = np.zeros(pixels * pixels)
    if cells.cell_m * np.sqrt(2) <= pixel_m:  # two or more cells in each pixel
        r, c = np.floor(row + 0.5).astype(np.intp), np.floor(column + 0.5).astype(np.intp)
        held_in = (r >= 0) & (r < pixels) & (c >= 0) & (c < pixels)
        index = (r * pixels + c)[held_in]
        count = np.bincount(index, minlength=pixels * pixels)
        total = np.bincount(index, incision[held_in], minlength=pixels * pixels)
    empty = np.flatnonzero(count == 0)
    if empty.size:
        centres = (np.arange(pixels) + 0.5) * pixel_m - radius_m
        gx, gy = centres[empty % pixels], -centres[empty // pixels]
        distance, nearest = KDTree(np.stack((x, y), axis=1)).query(
            np.stack((gx, gy), axis=1), k=4, workers=-1
        )
        weight = 1.0 / np.maximum(distance, 1e-3 * pixel_m) ** 2
        total[empty] = np.sum(weight * incision[nearest], axis=1) / np.sum(weight, axis=1)
        count[empty] = 1
    return (total / count).reshape(rough.shape)


def display_relief(window: RegionWindow) -> F64:
    """Elevation plus sub-tile ridges and valleys for shading only (never exported).

    The roughened relief (``display_rough``) is cut by the valleys the window
    carved on its routing cells (``display_valleys``), at most REGION_VALLEY_DEPTH
    times the detail its own level's band adds, so relief the tiles already carry
    gains no valleys.
    """
    z = np.nan_to_num(window.elevation_m, nan=-200.0)
    land = window.land
    if not land.any():
        return z
    found = display_rough(
        window.elevation_m, land, window.uplift_m_yr, window.points, window.pixel_m,
        window.detail_spacing_m, window.seed, window.planet_m, window.detail_bands_m,
    )
    rough, tile_slope = found.rough, found.tile_slope
    # Flats and plateaus stay smooth at this scale, so incision follows the tile
    # relief's slope.
    steep = np.clip((tile_slope - 0.006) / 0.024, 0, 1)
    # Blurring the incision widens one-cell channels into valleys as wide as the
    # cells they were carved on, whatever the pixels.
    width = REGION_VALLEY_WIDTH * valley_cell_m(window.detail_spacing_m)
    depth = gaussian_filter(
        np.clip(window.valleys_m, 0, found.amplitude) * steep, width / window.pixel_m
    )
    relief = gaussian_filter(rough - depth, 0.5)
    # Linear (seif) dunes run along the resultant wind in sand seas, ~2 km apart
    # and tens of metres high; they break up and wander along their length.
    climate = window.climate
    if climate is not None and window.wind is not None:
        erg = np.where(
            land,
            erg_cover(
                window.points, window.planet_m, climate,
                tile_slope * slope_factor(window.detail_spacing_m, window.uplift_m_yr),
                window_position(window, relief),
                REGION_SLOPE_SCALE,
            ),
            0.0,
        )
        if erg.max() > 0.05:
            crest = dune_crests(
                window.points, window.planet_m, gaussian_filter(window.wind, (6, 6, 0)),
                window.pixel_m, erg > 0.05,
            )
            breakup = _smooth_step(
                eroded_fbm(
                    window.points, np.zeros(len(window.points)), 73, 3,
                    window.planet_m / 12e3, 0.5, 0.0,
                ).reshape(z.shape),
                -0.3, 0.2,
            )
            relief = relief + DUNE_HEIGHT_M * erg * breakup * crest
    relief = trap_benches(window, relief)
    if window.ice_surface_m is not None:
        # Ice fills the relief up to its surface; nunataks rise through it.
        relief = np.fmax(relief, window.ice_surface_m)
    return np.where(land, np.maximum(relief, 1.0), z)


def trap_benches(window: RegionWindow, relief: F64) -> F64:
    """``relief`` with the benches of flat-lying flood-basalt flows.

    Flood basalts weather into stepped escarpments: each resistant package of lava
    flows holds a bench (the "trap" stairs of the Deccan and Columbia River
    plateaus). Benches wander up and down as flows thicken and thin, and wear
    down on some slopes, so they do not trace the contours. Flows folded in a
    rising belt hold none, and perennial snow and glaciers bury them: ruled
    terraces across a 7.9 km fold-belt summit read as contour lines on the ice.
    """
    if not window.basalt.any():
        return relief
    flat_lying = 1 - _smooth_step(window.uplift_m_yr, *TRAP_FOLDED_UPLIFT_M_YR)
    weight = window.basalt * flat_lying
    climate = window.climate
    if climate is not None:
        # The snowline's summer temperature (as ``perennial_snow`` reckons it), at
        # the tile relief: display relief must not depend on its own shading.
        cold = equilibrium_line_c(climate.precipitation_mm) - climate.warm_season_c
        weight = weight * (1 - _smooth_step(cold, -1.5, 0.5))
    if not np.any(weight > 0.01):
        return relief
    zeros = np.zeros(len(window.points))
    shape = relief.shape

    def noise(seed: int, wavelength_m: float) -> F64:
        return eroded_fbm(
            window.points, zeros, seed, 3, window.planet_m / wavelength_m, 0.5, 0.0
        ).reshape(shape)

    wear = _smooth_step(noise(TRAP_SEED, TRAP_WEAR_M), -0.25, 0.25)
    phase = relief / TRAP_STEP_M + TRAP_WANDER * noise(TRAP_SEED + 1, TRAP_WANDER_M)
    level = np.floor(phase)
    benches = level + np.clip((phase - level - 0.7) / 0.3, 0, 1) ** 2
    return relief + TRAP_STEP_M * (benches - phase) * 0.8 * (0.3 + 0.7 * wear) * weight


def dune_crests(points: F64, planet_m: float, wind: F64, pixel_m: float, where: B) -> F64:
    """Linear (seif) dune crests (0..1) that run along the resultant ``wind``.

    Noise at the dune spacing, anchored to the world, is averaged along the wind
    over DUNE_LENGTH_M (line integral convolution, Cabral and Leedom 1993), and
    crests stand along the zero contours of the result. They run with the wind
    wherever it turns, join in Y-junctions and leave flat corridors between them,
    and a place has the same dunes in every window. A phase measured across the
    wind from the window's corner had drawn rings and whorls wherever the wind or
    the spacing varied. Dunes fade out on maps too coarse to resolve their
    spacing. Only ``where`` pixels are computed.
    """
    out = np.zeros(where.shape)
    resolved = float(_smooth_step(np.array(DUNE_SPACING_M / pixel_m), 2.0, 4.0))
    if not where.any() or resolved <= 0:
        return out
    noise = eroded_fbm(
        points, np.zeros(len(points)), DUNE_SEED, 2, planet_m / DUNE_SPACING_M, 0.5, 0.0
    ).reshape(where.shape)
    rows, columns = (v.astype(np.float64) for v in np.nonzero(where))
    east = wind[..., 0][where]
    north = wind[..., 1][where]
    speed = np.maximum(np.hypot(east, north), 1e-9)
    half = 0.5 * DUNE_LENGTH_M / pixel_m
    step = max(1.0, half / 16)
    # East is +column, north is -row.
    dc, dr = east / speed * step, -north / speed * step
    count = max(1, int(half / step))
    total, weights = np.zeros(len(rows)), 0.0
    for k in range(-count, count + 1):
        weight = np.cos(0.5 * np.pi * k / (count + 1)) ** 2
        total += weight * map_coordinates(
            noise, (rows + k * dr, columns + k * dc), order=1, mode="nearest"
        )
        weights += weight
    streak = total / weights / DUNE_STREAK_STD
    out[where] = resolved * (1 - _smooth_step(np.abs(streak), 0.0, DUNE_CREST_WIDTH)) ** 2
    return out


def window_ice_cover(window: RegionWindow, relief: F64) -> F64:
    """Anti-aliased ice cover (0..1) of a window's display relief."""
    if window.ice_surface_m is None:
        return np.zeros(relief.shape)
    covered = window.land & (relief <= np.nan_to_num(window.ice_surface_m, nan=-1e9) + 0.01)
    return gaussian_filter(covered.astype(np.float64), 0.6)


def _smooth_step(x: F64, a: float, b: float) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def masked_mean(values: F64, mask: B, sigma: float) -> F64:
    """Gaussian mean of ``values`` over ``mask`` only, normalised by the kernel's share in it."""
    held = gaussian_filter(np.where(mask, values, 0.0), sigma)
    return held / np.maximum(gaussian_filter(mask.astype(np.float64), sigma), 1e-9)


def _position_grid(pixels: int, pixel_m: float, sigma_m: float) -> tuple[int, int, int]:
    """Pixels per cell, margin in cells and inner cells of the grid a position mean uses.

    Cells are an eighth of ``sigma_m`` or one pixel, and the grid reaches three
    sigmas beyond the window's square.
    """
    block = max(1, int(sigma_m / 8 / pixel_m))
    margin = int(np.ceil(3 * sigma_m / (block * pixel_m)))
    return block, margin, -(-pixels // block)


def _position_cells(values: F64, block: int, margin: int, inner: int) -> F64:
    """``values`` on a window's square averaged into the inner cells of a position grid."""
    pad = inner * block - values.shape[0]
    padded = np.pad(values, ((0, pad), (0, pad)))
    cells = np.zeros((inner + 2 * margin,) * 2)
    cells[margin : margin + inner, margin : margin + inner] = padded.reshape(
        inner, block, inner, block
    ).mean(axis=(1, 3))
    return cells


def _position_mean(cells: F64, pixels: int, block: int, margin: int, sigma_cells: float) -> F64:
    """The Gaussian mean of a position grid's ``cells`` at each pixel of the window."""
    mean = gaussian_filter(cells, sigma_cells, mode="nearest")
    at = margin + (np.arange(pixels) + 0.5) / block - 0.5
    return map_coordinates(mean, np.meshgrid(at, at, indexing="ij"), order=1, mode="nearest")


def _disc_mean(values: F64, inside: B, pixel_m: float, sigma_m: float) -> F64:
    """Gaussian mean of ``values`` over the disc ``inside`` only."""
    pixels = values.shape[0]
    block, margin, inner = _position_grid(pixels, pixel_m, sigma_m)
    sigma_cells = sigma_m / (block * pixel_m)
    held = _position_mean(
        _position_cells(np.where(inside, values, 0.0), block, margin, inner),
        pixels, block, margin, sigma_cells,
    )
    share = _position_mean(
        _position_cells(inside.astype(np.float64), block, margin, inner),
        pixels, block, margin, sigma_cells,
    )
    return held / np.maximum(share, 1e-9)


def window_surroundings(
    planet: RegionalParent, centre: tuple[float, float], radius_m: float, points: F64, inside: B
) -> F64:
    """How the ground beyond a window's disc moves each terrain-position mean.

    One layer per REGION_POSITION_SCALES sigma: at each pixel, the planet's land
    surface (with its ice; sea level at sea) has this Gaussian mean less its mean
    over the disc ``inside`` alone. The window's ground differs from the planet's
    by its relief, but much less in how it changes over tens of kilometres.
    """
    ground = planet.surface_m
    if planet.ice is not None and planet.planet_mesh is None:
        ground = ground + np.where(planet.land, planet.ice.thickness_m, 0.0)
    pixels = inside.shape[0]
    pixel_m = 2 * radius_m / pixels
    own = planet.sample(points, ground).reshape(inside.shape)
    layers = []
    for sigma_m, _, _ in REGION_POSITION_SCALES:
        block, margin, inner = _position_grid(pixels, pixel_m, sigma_m)
        cells = _position_cells(np.where(inside, own, 0.0), block, margin, inner)
        outside = 1.0 - _position_cells(inside.astype(np.float64), block, margin, inner)
        rows, columns = np.nonzero(outside > 0)
        cell_m = block * pixel_m
        xyz = inverse_aeqd(
            ((columns - margin + 0.5) * cell_m - radius_m).astype(np.float64),
            (radius_m - (rows - margin + 0.5) * cell_m).astype(np.float64),
            *centre,
            planet.mesh.radius_m,
        )
        cells[rows, columns] += outside[rows, columns] * planet.sample(xyz, ground)
        full = _position_mean(cells, pixels, block, margin, sigma_m / cell_m)
        layers.append(full - _disc_mean(own, inside, pixel_m, sigma_m))
    return np.stack(layers)


def window_position(window: RegionWindow, z: F64) -> F64:
    """Valley (-1) to ridge (+1) position of display relief ``z``.

    Within 3 km it compares the valleys and ridges the map draws, ``z`` itself, with
    their Gaussian mean; over 15 km the height colour sees (``display_height``), on
    which valley carving's uneven lowering of level-1 display relief leaves no
    broad valleys (REGION_POSITION_SCALES; sea level at sea). Each mean is taken over
    the window's disc and moved as the planet's surface beyond it moves it
    (``window.surroundings_m``), so it does not depend on how far the window reaches.
    Over the disc alone a local map's 15 km means were mostly its own mean: on
    Aethelara a belt that read as ridge on its province read as neither on its local
    map, which drew it greener and 3.7 luminance levels darker.
    """
    drawn = np.where(window.land, z, 0.0)
    height = np.where(window.land, display_height(window, z), 0.0)
    inside = np.isfinite(window.elevation_m)
    total = np.zeros_like(height)
    for (sigma_m, weight, scale_m), field, beyond in zip(
        REGION_POSITION_SCALES, (drawn, height), window.surroundings_m, strict=True
    ):
        mean = _disc_mean(field, inside, window.pixel_m, sigma_m) + beyond
        total += weight * np.tanh((field - mean) / scale_m)
    return total


def display_lift(z: F64, surface_m: F64, land: B, spacing_px: float) -> F64:
    """Height of display relief ``z`` above the ground's ``surface_m``, as colour sees it.

    Display relief stands in for relief the level's mesh cannot resolve, so only
    its departure from its own mean over a mesh spacing (``spacing_px``) counts.
    Its mean is no height: valley carving lowers it everywhere, level-1 display
    relief by about 750 m on steep Aethelara ground, and lapse-correcting that
    drew the region's mountains 5 C warmer than the tiles under them.
    """
    offset = np.where(land, z - surface_m, 0.0)
    return np.where(land, offset - masked_mean(offset, land, spacing_px), 0.0)


def display_height(window: RegionWindow, z: F64) -> F64:
    """The height colour, tints and contours see for the window's display relief ``z``.

    It is the ground, or an ice sheet's surface, which is real height, plus the
    display relief's departure from its own mean (``display_lift``). Coloured by
    its own height, display relief stood up to 1.4 km below the tiles at level 1
    on steep Aethelara ground, 0.7 km at level 2 and 0.3 km at level 3, so each
    level tinted, contoured and capped with rock the same ground at another height.
    """
    ground = np.nan_to_num(window.elevation_m)
    surface = ground if window.ice_surface_m is None else np.fmax(ground, window.ice_surface_m)
    return surface + display_lift(z, surface, window.land, window.detail_spacing_m / window.pixel_m)


def display_climate(window: RegionWindow, climate: LocalClimate, z: F64) -> LocalClimate:
    """The window's ``climate`` lapse-corrected to its display relief ``z``.

    The climate holds at the tile relief; it cools with the height colour sees
    above it (``display_height``), so an ice sheet's whole thickness cools and
    display detail only about its own mean.
    """
    lift = display_height(window, z) - np.nan_to_num(window.elevation_m)
    cooling = window.lapse_c_per_km * lift / 1000
    return LocalClimate(
        climate.temperature_c - cooling, climate.warm_season_c - cooling,
        climate.precipitation_mm, climate.pet_mm, climate.growing_mm,
    )


def slope_factor(spacing_m: float, uplift_m_yr: F64) -> F64:
    """Slopes of a level with mesh ``spacing_m`` times this are as level 1 would make them.

    Below REGION_FINE_SPACING_M, ground rising at ``uplift_m_yr`` steepens less the
    faster it erodes.
    """
    coarse = max(spacing_m, REGION_FINE_SPACING_M)
    factor = (
        (coarse + REGION_HILLSLOPE_M) / (REGION_SLOPE_SPACING_M + REGION_HILLSLOPE_M)
    ) ** REGION_SLOPE_EXPONENT
    if spacing_m >= REGION_FINE_SPACING_M:
        return np.full(np.shape(uplift_m_yr), factor)
    slow, fast = np.log10(REGION_FAST_RATES)
    rate = np.log10(np.maximum(uplift_m_yr, REGION_SLOWEST_RATE))
    share = np.clip((rate - slow) / (fast - slow), 0.0, 1.0)
    exponent = REGION_SLOPE_EXPONENT + share * (REGION_FAST_EXPONENT - REGION_SLOPE_EXPONENT)
    return factor * ((spacing_m + REGION_HILLSLOPE_M) / (coarse + REGION_HILLSLOPE_M)) ** exponent


def window_shading(window: RegionWindow, z: F64) -> tuple[F64, F64]:
    """Slope and hillshade of display relief ``z`` as the level-1 mesh would show them.

    The slope, which colours, vegetation and waterfalls see, is the gradient scaled
    by ``slope_factor``: their thresholds hold for level 1. In the hillshade the
    slope of ``z`` smoothed over REGION_SLOPE_RESOLVED_M counts in full and only the
    rest is scaled. Scaled whole, the gradient flattened the mountain flanks that
    every level resolves alike: on Aethelara's steepest range a local map shaded
    0.86 of flat ground where its region shaded 0.62, and read brighter by 8-11
    luminance levels per level. Colours seeing that split gradient found finer
    levels' slopes 1.2-1.5 times level 1's, so provinces drew more rock and bare
    ground than their region.
    """
    north, east = (np.asarray(g, dtype=np.float64) for g in np.gradient(z, window.pixel_m))
    factor = slope_factor(window.detail_spacing_m, window.uplift_m_yr)
    slope = factor * np.hypot(north, east)
    if window.detail_spacing_m < REGION_SLOPE_SPACING_M:
        inside = np.isfinite(window.elevation_m)
        sigma = REGION_SLOPE_RESOLVED_M / window.pixel_m
        weight = _wide_blur(inside.astype(np.float64), sigma)
        resolved = _wide_blur(np.where(inside, z, 0.0), sigma) / np.maximum(weight, 1e-9)
        broad_north, broad_east = (
            np.asarray(g, dtype=np.float64) for g in np.gradient(resolved, window.pixel_m)
        )
        north = broad_north + factor * (north - broad_north)
        east = broad_east + factor * (east - broad_east)
    else:
        # A mesh coarser than level 1 resolves less than it: all its slopes scale.
        north, east = factor * north, factor * east
    _, light = shading(east, north, REGION_EXAGGERATION)
    return slope, light


def window_land_cover(
    window: RegionWindow, z: F64, slope: F64
) -> tuple[LocalClimate, LandCover, F64] | None:
    """The climate shown, the land cover and the terrain position on display relief ``z``.

    ``slope`` is as colours see it (``window_shading``). None without a climate.
    """
    if window.climate is None:
        return None
    shown = display_climate(window, window.climate, z)
    position = window_position(window, z)
    cover = land_cover(
        window.points, window.planet_m, shown, slope, position, window.river_belts,
        REGION_MOSAIC_WAVELENGTH_M, REGION_SLOPE_SCALE,
    )
    return shown, cover, position


def window_image(window: RegionWindow, *, atlas: bool) -> Image.Image:
    """Natural-colour (atlas) or shaded hypsometric view of a regional window."""
    z = display_relief(window)
    slope, light = window_shading(window, z)
    height = display_height(window, z)
    land = window.land
    rivers = window.drawn_rivers()
    perennial = window.rivers
    covered = window_land_cover(window, z, slope) if atlas else None
    if covered is not None:
        shown, cover, position = covered
        # Streams run beneath perennial snow and glaciers, as beneath ice sheets.
        open_ground = 1 - perennial_snow(
            window.points, window.planet_m, shown, slope, light, position
        )
        rivers, perennial = rivers * open_ground, perennial * open_ground
        canopy = (
            window_trees(window.seed, window.centre, window.radius_m, cover.tree, window.planet_m)
            if draws_trees(window.pixel_m, window.detail_spacing_m <= LOCAL_SPACING_M)
            else None
        )
        land_rgb = land_colour(
            window.points, window.planet_m, shown, cover, slope, light, position,
            window.volcanic,
            REGION_SLOPE_SCALE,
            window.basalt,
            window.cover,
            (
                None
                if window.ice_balance_m is None
                else IcePixels(window_ice_cover(window, z), window.ice_balance_m)
            ),
            None if canopy is None else canopy.crown,
        )
        if canopy is not None:
            # Neighbouring crowns differ a little in shade, so a closed canopy shows its trees.
            land_rgb *= (1 + CROWN_TINT * canopy.tint * canopy.crown)[..., None]
    else:
        land_rgb = ramp(height, HYPSOMETRIC) * (0.30 + 0.70 * np.clip(light, 0, 1.5))[..., None]
    rgb = blend_coast(land_rgb, sea_depth_colour(-z, light), land, window.land_cover)
    # Closed lakes hold saline water at the area their water balance gives them;
    # only dry closed hollows are playas.
    rgb = _paint_soft(rgb, window.lakes & ~window.salt, LAKE)
    rgb = _paint_soft(rgb, window.lakes & window.salt, SALINE_LAKE)
    rgb = paint_playa(rgb, window.points, window.planet_m, window.playa, window.pixel_m)
    alpha = (0.9 * rivers)[..., None]
    rgb = rgb * (1 - alpha) + np.asarray(RIVER, dtype=np.float64) * alpha
    rgb = paint_falls(rgb, perennial * land, slope, REGION_FALLS_SLOPE)
    rgb[~np.isfinite(window.elevation_m)] = (36, 54, 82)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def _paint_soft(rgb: F64, mask: B, colour: tuple[int, int, int]) -> F64:
    """``colour`` over ``mask`` with soft, anti-aliased shores, as the world map draws lakes."""
    if not mask.any():
        return rgb
    alpha = gaussian_filter(mask.astype(np.float64), 0.7)[..., None]
    return rgb * (1 - alpha) + np.asarray(colour, dtype=np.float64) * alpha


def window_topographic(window: RegionWindow) -> Image.Image:
    """Topographic view of a regional window: tints, contours, hillshade and water."""
    z = display_relief(window)
    _, light = window_shading(window, z)
    shown = np.where(np.isfinite(window.elevation_m), display_height(window, z), np.nan)
    return topographic_image(
        shown, window.land, window.lakes, window.drawn_rivers(), light, window.pixel_m,
        window.pixel_m,
        window_ice_cover(window, z) > 0.5, local=True, playa=window.playa,
    )


def window_parchment(window: RegionWindow, seed: int = 0) -> Image.Image | None:
    """A regional window as a hand-drawn map (needs climate for land cover)."""
    if window.climate is None:
        return None
    z = display_relief(window)
    slope, light = window_shading(window, z)
    covered = window_land_cover(window, z, slope)
    assert covered is not None
    shown, cover, _ = covered
    height = np.where(np.isfinite(window.elevation_m), display_height(window, z), np.nan)
    inputs = parchment_inputs(
        shown, cover, height, window.land,
        window.lakes | window.playa, window.drawn_rivers(), light,
        window_ice_cover(window, z) > 0.5,
    )
    places = window_places(
        window.seed, window.centre, window.radius_m, window.pixels, window.planet_m
    )
    symbol_px = float(np.clip(window.pixels / 45, 12, 30))
    return parchment_image(inputs, places, seed, symbol_px, framed=False)


def window_cover(window: RegionWindow) -> Image.Image | None:
    """A regional window's land-cover classes (``map_cover``); None without a climate."""
    if window.climate is None:
        return None
    z = display_relief(window)
    slope, light = window_shading(window, z)
    covered = window_land_cover(window, z, slope)
    assert covered is not None
    shown, cover, _ = covered
    land = window.land
    ice = window_ice_cover(window, z) > 0.5
    classes = cover_classes(
        cover, shown, land, ice, display_height(window, z), window.lapse_c_per_km
    )
    rgb = blend_coast(
        cover_colour(classes, cover.wetland, light), sea_depth_colour(-z, light), land,
        window.land_cover,
    )
    rgb = _paint_soft(rgb, window.lakes & ~window.salt, LAKE)
    rgb = _paint_soft(rgb, window.lakes & window.salt, SALINE_LAKE)
    rgb = paint_playa(rgb, window.points, window.planet_m, window.playa, window.pixel_m)
    alpha = (0.9 * window.drawn_rivers() * ~ice)[..., None]
    rgb = rgb * (1 - alpha) + np.asarray(RIVER, dtype=np.float64) * alpha
    rgb[~np.isfinite(window.elevation_m)] = (36, 54, 82)
    return Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8))


def aeqd_crs_wkt(lon0: float, lat0: float, radius_m: float) -> str:
    return CRS.from_proj4(
        f"+proj=aeqd +lat_0={lat0!r} +lon_0={lon0!r} +R={radius_m!r} +units=m +no_defs"
    ).to_wkt()


def write_region(
    window: RegionWindow,
    parent_sha256: str,
    settings: RegionalSettings,
    store_key: str,
    destination: Path,
    planet_m: float,
    level: int = 1,
    unknown: B | None = None,
) -> Path:
    """Write a region's data and images into the new folder ``destination``, its manifest
    last. ``unknown`` (one value per pixel) is land a party does not know at this level:
    the images show the unknown overlay there and the elevation is left empty."""
    target = destination.absolute()
    if target.exists() or target.is_symlink():
        raise FileExistsError(f"Region destination already exists: {target}")
    if unknown is not None and unknown.shape != (window.pixels, window.pixels):
        raise ValueError("The unknown land needs one value per pixel of the window.")
    target.mkdir(parents=True)
    names = []
    lon0, lat0 = window.centre

    def save(image: Image.Image, name: str) -> None:
        if unknown is not None:
            image = paint_unknown(image, unknown, name.removesuffix(".png"))
        image.save(target / name)
        names.append(name)

    transform = Affine(window.pixel_m, 0, -window.radius_m, 0, -window.pixel_m, window.radius_m)
    with (target / "elevation.tif").open("xb"):
        pass
    with (
        rasterio.Env(GDAL_PAM_ENABLED=False, GDAL_NUM_THREADS="1"),
        rasterio.open(
            target / "elevation.tif",
            "w",
            driver="GTiff",
            width=window.pixels,
            height=window.pixels,
            count=1,
            dtype="float32",
            crs=cast(Any, CRS.from_wkt(aeqd_crs_wkt(lon0, lat0, planet_m))),
            transform=transform,
            nodata=float("nan"),
            compress="deflate",
            predictor=3,
        ) as dataset,
    ):
        elevation = window.elevation_m.astype(np.float32)
        if unknown is not None:
            elevation[unknown] = np.nan
        dataset.write(elevation, 1)
        dataset.set_band_unit(1, "m")
    names.append("elevation.tif")
    save(window_image(window, atlas=False), "relief.png")
    if window.climate is not None:
        save(window_image(window, atlas=True), "atlas.png")
    save(window_topographic(window), "topographic.png")
    parchment = window_parchment(window)
    if parchment is not None:
        save(parchment, "parchment.png")
    cover = window_cover(window)
    if cover is not None:
        save(cover, "cover.png")
    manifest: dict[str, object] = {
        "schema": REGION_SCHEMA,
        "version": REGION_VERSION,
        "status": "experimental",
        "algorithm": REGIONAL_ALGORITHM,
        "parent_build_sha256": parent_sha256,
        "centre_lonlat_deg": [lon0, lat0],
        "radius_km": window.radius_m / 1000,
        "level": level,
        "pixels": window.pixels,
        "settings": asdict(settings),
        "tile_store": store_key,
        "tiles": list(window.tiles),
        "crs_wkt": aeqd_crs_wkt(lon0, lat0, planet_m),
        "outputs": {
            name: {"sha256": file_sha256(target / name), "bytes": (target / name).stat().st_size}
            for name in names
        },
    }
    manifest["region_sha256"] = sha256(canonical_json(manifest)).hexdigest()
    pending = target / "manifest.pending"
    pending.write_bytes(canonical_json(manifest))
    pending.replace(target / "manifest.json")
    return target / "manifest.json"


__all__ = ["RegionWindow", "TileStore", "compose_window", "json", "window_image", "write_region"]
