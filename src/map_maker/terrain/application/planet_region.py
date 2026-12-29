"""Regional planet detail from cached blended tiles, at nested levels (experimental M6).

Level 1 tiles are enriched from the planet (ADR-0086). Level-n tiles are enriched
from a level parent built from cached level n-1 tiles (ADR-0088). Coarser tiles
are generated first, recursively, and every level is cached by its settings.
Tiles come from the planet without wonders and are cached under its identity;
windows draw the wonders on top (ADR-0097).
"""

import os
import tempfile
from collections.abc import Callable
from concurrent.futures import FIRST_COMPLETED, Future, ProcessPoolExecutor, wait
from dataclasses import dataclass
from pathlib import Path

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.adapters.known_mask import KnownMask, known_level
from map_maker.terrain.adapters.planet_load import LoadedPlanet, read_planet_parent
from map_maker.terrain.adapters.planet_region import (
    ROUTE_PAD,
    RegionWindow,
    TileStore,
    compose_window,
    write_region,
)
from map_maker.terrain.adapters.relief_library import earth_levels
from map_maker.terrain.adapters.shared_pickle import read_shared, write_shared
from map_maker.terrain.application.build_memory import (
    fitting_workers,
    region_need,
    require_memory,
)
from map_maker.terrain.domain.planet import (
    REGION_LEVEL_MAX_RADIUS_KM,
    REGION_LEVELS,
    RegionalSettings,
)
from map_maker.terrain.pipeline.control import CancellationToken, ProgressCallback, check_cancelled
from map_maker.terrain.pipeline.planet_levels import level_parent, level_parent_radius
from map_maker.terrain.pipeline.planet_regional import RegionalParent
from map_maker.terrain.pipeline.planet_tiles import (
    READ_LEVELS,
    ReliefWarp,
    TileGrid,
    TileSurface,
    generate_tile,
    kernel_threads_each,
    use_kernel_threads,
)

DEFAULT_REGION_PIXELS = 1024
# Rivers a level draws: those gathering as much water as this area of land at the
# mean runoff. Each finer level draws rivers a tenth as large, so river length per
# area about triples per level, as on Earth (HydroRIVERS) between those sizes, and its
# rivers keep about the ink per pixel of the level above.
LEVEL_RIVER_KM2 = (2_000.0, 200.0, 20.0)
MIN_REGION_RADIUS_KM = 2.0


def default_cache(planet: Path) -> Path:
    """Tiles live beside the immutable planet build, never inside it."""
    folder = planet if planet.is_dir() else planet.parent
    return folder.parent / f"{folder.name}.tiles"


def default_workers() -> int:
    return max(1, min(8, (os.cpu_count() or 2) - 1))


@dataclass(frozen=True)
class _LevelJob:
    """What a tile process needs to generate tiles of one level."""

    planet: RegionalParent
    level: int
    grid: TileGrid
    settings: RegionalSettings
    store: TileStore
    coarse_grid: TileGrid | None  # the level above (None at level 1)
    coarse_settings: RegionalSettings | None
    coarse_store: TileStore | None
    coarse_relief: ReliefWarp | None  # where tile parents sample the level above

    def generate(self, tile: int, cancellation: CancellationToken | None = None) -> None:
        self.store.save(
            tile,
            generate_tile(
                self.tile_parent(tile), self.grid, tile, self.settings, level=self.level,
                earth=earth_levels() if reads_earth(self.planet, self.level) else None,
                cancellation=cancellation,
            ),
        )

    def tile_parent(self, tile: int) -> RegionalParent:
        if (
            self.coarse_grid is None
            or self.coarse_store is None
            or self.coarse_settings is None
            or self.coarse_relief is None
        ):
            return self.planet
        centre = self.grid.lonlat(tile)
        reach = self.grid.support_m + self.grid.halo_m
        needed = self.coarse_grid.tiles_near(
            centre,
            level_parent_radius(self.planet, reach, self.coarse_settings.spacing_km)
            + self.coarse_relief.reach_m,
        )
        radius_m = self.planet.mesh.radius_m
        coarse = {t: self.coarse_store.load(t, radius_m) for t in needed}
        return level_parent(
            self.planet, self.coarse_grid, coarse, centre, reach,
            self.coarse_settings.spacing_km, self.coarse_relief,
        )


def reads_earth(planet: RegionalParent, level: int) -> bool:
    """Whether tiles of ``level`` are read from Earth's relief instead of enriched."""
    if planet.settings.relief == "stitched" and planet.stitch is None:
        raise ValueError(
            "This stitched planet does not say which patch of Earth lies where, so it has no "
            "regional detail; generate the planet again."
        )
    return planet.stitch is not None and level <= READ_LEVELS


_worker_job: _LevelJob | None = None


def _start_worker(path: str, threads: int) -> None:
    global _worker_job
    use_kernel_threads(threads)
    job = read_shared(Path(path))
    assert isinstance(job, _LevelJob)
    _worker_job = job


def _generate(tile: int) -> int:
    assert _worker_job is not None
    _worker_job.generate(tile)
    return tile


def _run_jobs(
    job: _LevelJob,
    missing: list[int],
    total: int,
    done: int,
    *,
    workers: int,
    progress: Callable[[int, int], None] | None,
    cancellation: CancellationToken | None,
) -> None:
    if missing and workers <= 1:
        for tile in missing:
            check_cancelled(cancellation)
            job.generate(tile, cancellation)
            done += 1
            if progress is not None:
                progress(done, total)
    elif missing:
        # The job holds the whole parent planet, 1.3 GB at 3.2M nodes: too much for
        # the pipe that starts a worker process on Windows, and for a copy in every
        # process. It is written to a file beside the tiles, which the workers map
        # and share.
        job.store.directory.mkdir(parents=True, exist_ok=True)
        handle, path = tempfile.mkstemp(prefix=".job-", suffix=".shared", dir=job.store.directory)
        os.close(handle)
        try:
            write_shared(job, Path(path))
            processes = min(workers, len(missing))
            with ProcessPoolExecutor(
                max_workers=processes, initializer=_start_worker,
                initargs=(path, kernel_threads_each(processes)),
            ) as pool:
                pending: set[Future[int]] = {pool.submit(_generate, tile) for tile in missing}
                while pending:
                    finished, pending = wait(pending, timeout=0.5, return_when=FIRST_COMPLETED)
                    for future in finished:
                        future.result()
                        done += 1
                        if progress is not None:
                            progress(done, total)
                    if cancellation is not None and cancellation.is_cancelled:
                        for future in pending:
                            future.cancel()
                        check_cancelled(cancellation)
        finally:
            os.unlink(path)


def ensure_level_tiles(
    planet: RegionalParent,
    parent_sha256: str,
    cache: Path,
    level: int,
    tiles: tuple[int, ...],
    levels: tuple[RegionalSettings, ...],
    *,
    workers: int,
    progress: Callable[[int, int, int], None] | None = None,
    cancellation: CancellationToken | None = None,
) -> tuple[TileGrid, dict[int, TileSurface]]:
    """Level ``level`` tiles, generating any missing ones and the coarser tiles they need.

    ``progress(level, done, total)`` reports each level as it is generated.
    """
    radius_m = planet.mesh.radius_m
    settings = levels[level - 1]
    grid = TileGrid.for_planet(radius_m, settings)
    store = TileStore(cache, parent_sha256, settings, level)
    missing = [tile for tile in tiles if not store.has(tile)]
    coarse_grid = coarse_settings = coarse_store = coarse_relief = None
    if missing and level > 1 and not reads_earth(planet, level):
        coarse_settings = levels[level - 2]
        coarse_grid = TileGrid.for_planet(radius_m, coarse_settings)
        coarse_store = TileStore(cache, parent_sha256, coarse_settings, level - 1)
        coarse_relief = ReliefWarp.for_parent(
            levels, level, planet.settings.seed, planet.stitch is not None
        )
        reach = level_parent_radius(
            planet, grid.support_m + grid.halo_m, coarse_settings.spacing_km
        ) + coarse_relief.reach_m
        coarse_needed = sorted({
            t for tile in missing for t in coarse_grid.tiles_near(grid.lonlat(tile), reach)
        })
        ensure_level_tiles(
            planet, parent_sha256, cache, level - 1, tuple(coarse_needed), levels,
            workers=workers, progress=progress, cancellation=cancellation,
        )
    job = _LevelJob(
        planet, level, grid, settings, store, coarse_grid, coarse_settings, coarse_store,
        coarse_relief,
    )

    def report(done: int, total: int) -> None:
        if progress is not None:
            progress(level, done, total)

    report(len(tiles) - len(missing), len(tiles))
    _run_jobs(
        job, missing, len(tiles), len(tiles) - len(missing), workers=workers,
        progress=report, cancellation=cancellation,
    )
    check_cancelled(cancellation)
    return grid, {tile: store.load(tile, radius_m) for tile in tiles}


def ensure_tiles(
    parent: RegionalParent,
    store: TileStore,
    grid: TileGrid,
    settings: RegionalSettings,
    tiles: tuple[int, ...],
    *,
    workers: int,
    progress: Callable[[int, int], None] | None = None,
    cancellation: CancellationToken | None = None,
) -> dict[int, TileSurface]:
    """Level-1 tiles of ``parent`` in ``store`` (generated when missing)."""
    job = _LevelJob(parent, 1, grid, settings, store, None, None, None, None)
    missing = [tile for tile in tiles if not store.has(tile)]
    if progress is not None:
        progress(len(tiles) - len(missing), len(tiles))
    _run_jobs(
        job, missing, len(tiles), len(tiles) - len(missing), workers=workers,
        progress=progress, cancellation=cancellation,
    )
    check_cancelled(cancellation)
    return {tile: store.load(tile, parent.mesh.radius_m) for tile in tiles}


@dataclass(frozen=True)
class RegionRun:
    window: RegionWindow
    parent_sha256: str
    settings: RegionalSettings
    store_key: str
    planet_m: float
    level: int = 1


def detail_levels(settings: RegionalSettings | None) -> tuple[RegionalSettings, ...]:
    """The nested level settings, with ``settings`` replacing level 1 when given."""
    return (settings or REGION_LEVELS[0], *REGION_LEVELS[1:])


def region_window(
    parent: RegionalParent,
    parent_sha256: str,
    cache: Path,
    centre: tuple[float, float],
    radius_km: float,
    settings: RegionalSettings | None = None,
    *,
    tiles_parent: RegionalParent | None = None,
    tiles_sha256: str | None = None,
    level: int = 1,
    levels: tuple[RegionalSettings, ...] | None = None,
    pixels: int = DEFAULT_REGION_PIXELS,
    river_km2: float | None = None,
    workers: int | None = None,
    progress: ProgressCallback | None = None,
    cancellation: CancellationToken | None = None,
    low_memory_ok: bool = False,
) -> RegionRun:
    """A window of nested detail ``level`` (1 region, 2 province, 3 local).

    Raises ``NotEnoughMemory`` before any tile is made when the machine has less memory
    available than the window is expected to need, unless ``low_memory_ok``. Left to
    choose (``workers`` None), the build takes as many tile processes as that memory has
    room for, and is refused only when not even one fits.

    ``tiles_parent`` is the planet without wonders that tiles are enriched from,
    cached under ``tiles_sha256`` (ADR-0097); both default to ``parent``, for a
    planet without wonders. ``river_km2`` defaults to the level's
    (``LEVEL_RIVER_KM2``).
    """
    tiles_parent = tiles_parent or parent
    tiles_sha256 = tiles_sha256 or parent_sha256
    levels = levels or detail_levels(settings)
    if type(level) is not int or not 1 <= level <= len(levels):
        raise ValueError(f"Detail level must be from 1 to {len(levels)}.")
    limit = REGION_LEVEL_MAX_RADIUS_KM[min(level, len(REGION_LEVEL_MAX_RADIUS_KM)) - 1]
    if river_km2 is None:
        river_km2 = LEVEL_RIVER_KM2[min(level, len(LEVEL_RIVER_KM2)) - 1]
    if not MIN_REGION_RADIUS_KM <= radius_km <= limit:
        raise ValueError(
            f"Level {level} windows need a radius from {MIN_REGION_RADIUS_KM:g} to {limit:,.0f} km."
        )
    if type(pixels) is not int or not 64 <= pixels <= 8192:
        raise ValueError("Region images need 64-8,192 pixels per side.")
    planet_m = parent.mesh.radius_m
    grid = TileGrid.for_planet(planet_m, levels[level - 1])
    # Windows are composed over a padded area so rivers do not depend on the window.
    reach_m = radius_km * 1e3 * ROUTE_PAD
    stitched = tiles_parent.stitch is not None
    relief = ReliefWarp.for_window(levels, level, tiles_parent.settings.seed, stitched)
    needed = grid.tiles_near(centre, reach_m + relief.reach_m)
    if not workers:
        most = default_workers()
        workers = fitting_workers(parent.mesh.size, len(needed), most)
        if workers < min(most, len(needed)) and progress is not None:
            progress(0.0, f"Memory is short: using {workers} of {most} tile processes")
    require_memory(
        region_need(parent.mesh.size, len(needed), workers), low_memory_ok=low_memory_ok
    )

    def tile_progress(at: int, done: int, total: int) -> None:
        if progress is not None:
            share = (at - 1 + done / max(total, 1)) / level
            progress(0.9 * share, f"Level {at} detail tiles: {done} of {total}")

    grid, tiles = ensure_level_tiles(
        tiles_parent, tiles_sha256, cache, level, needed, levels, workers=workers,
        progress=tile_progress, cancellation=cancellation,
    )
    window_parent = parent
    if level > 1:
        coarse_settings = levels[level - 2]
        coarse_grid = TileGrid.for_planet(planet_m, coarse_settings)
        coarse_relief = ReliefWarp.for_parent(
            levels, level, tiles_parent.settings.seed, stitched
        )
        coarse_needed = coarse_grid.tiles_near(
            centre,
            level_parent_radius(parent, reach_m, coarse_settings.spacing_km)
            + coarse_relief.reach_m,
        )
        _, coarse = ensure_level_tiles(
            tiles_parent, tiles_sha256, cache, level - 1, coarse_needed, levels,
            workers=workers, cancellation=cancellation,
        )
        if progress is not None:
            progress(0.91, "Preparing the coarser level")
        window_parent = level_parent(
            parent, coarse_grid, coarse, centre, reach_m, coarse_settings.spacing_km,
            coarse_relief,
        )
    if progress is not None:
        progress(0.92, "Blending tiles")
    window = compose_window(
        window_parent, grid, tiles, centre, radius_km, pixels, river_km2, relief=relief,
        spacing_m=levels[level - 1].spacing_km * 1e3,
        bands_m=tuple(each.spacing_km * 1e3 for each in levels[:level]), planet=parent,
    )
    check_cancelled(cancellation)
    store = TileStore(cache, tiles_sha256, levels[level - 1], level)
    return RegionRun(window, parent_sha256, levels[level - 1], store.key, planet_m, level)


def build_region(
    planet: Path,
    destination: Path,
    centre: tuple[float, float],
    radius_km: float,
    settings: RegionalSettings | None = None,
    *,
    level: int = 1,
    cache: Path | None = None,
    pixels: int = DEFAULT_REGION_PIXELS,
    river_km2: float | None = None,
    workers: int | None = None,
    progress: ProgressCallback | None = None,
    cancellation: CancellationToken | None = None,
    mask: KnownMask | None = None,
    low_memory_ok: bool = False,
) -> Path:
    """Build a regional window of the planet and write it to ``destination``. With
    ``mask`` (a party's known land), the window shows only where its known level is the
    window's level or more."""
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Region destination already exists: {destination}")
    loaded: LoadedPlanet = read_planet_parent(planet)
    run = region_window(
        loaded.parent, loaded.build_sha256, cache or default_cache(loaded.path), centre,
        radius_km, settings, tiles_parent=loaded.tiles, tiles_sha256=loaded.base_sha256,
        level=level, pixels=pixels, river_km2=river_km2, workers=workers, progress=progress,
        cancellation=cancellation, low_memory_ok=low_memory_ok,
    )
    unknown = None
    if mask is not None:
        points = run.window.points
        lon = np.degrees(np.arctan2(points[:, 1], points[:, 0]))
        lat = np.degrees(np.arcsin(np.clip(points[:, 2], -1.0, 1.0)))
        known = known_level(mask, lon, lat, run.planet_m / 1000)
        unknown = (known < run.level).reshape(run.window.pixels, run.window.pixels)
    return export_region(run, destination, unknown)


def export_region(run: RegionRun, destination: Path,
                  unknown: NDArray[np.bool_] | None = None) -> Path:
    return write_region(
        run.window, run.parent_sha256, run.settings, run.store_key, destination, run.planet_m,
        run.level, unknown,
    )
