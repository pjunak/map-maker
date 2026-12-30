"""Generate, preview and publish whole-planet relief from a world (experimental M2).

A planet is a base planet without wonders plus a wonder pass (ADR-0097). A run
keeps its base, so changed wonders are applied without eroding the planet again.
A run draws only the map its caller shows first; the others are drawn the first
time they are asked for (``PlanetRun.maps``).
"""

import os
from collections.abc import Sequence
from dataclasses import asdict, dataclass, replace
from hashlib import sha256
from importlib.metadata import version
from pathlib import Path

from map_maker.terrain.adapters.build_identity import canonical_json, file_sha256, runtime_identity
from map_maker.terrain.adapters.map_views import THEME_BY_LABEL, THEMES
from map_maker.terrain.adapters.planet_build import RELIEF_THEME, write_planet_build
from map_maker.terrain.adapters.planet_ground import GroundStore
from map_maker.terrain.adapters.planet_load import (
    OpenedPlanet,
    read_planet_result,
    stored_maps,
)
from map_maker.terrain.adapters.planet_maps import PlanetMaps
from map_maker.terrain.adapters.relief_library import earth_relief
from map_maker.terrain.adapters.world_geology import geology_document, read_geology
from map_maker.terrain.adapters.world_project import read_world_project, world_project_document
from map_maker.terrain.adapters.world_svg import parse_world_svg
from map_maker.terrain.adapters.world_wonders import read_wonders, wonders_sha256
from map_maker.terrain.application.build_memory import open_need, planet_need, require_memory
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.domain.wonders import WonderSettings
from map_maker.terrain.domain.world import WorldProject
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_wonders import WorldWonders
from map_maker.terrain.pipeline.control import (
    CancellationToken,
    ProgressCallback,
    check_cancelled,
    progress_part,
)
from map_maker.terrain.pipeline.planet import (
    BASE_SHARE,
    PlanetBase,
    PlanetResult,
    base_from_ground,
    finish_planet,
    generate_base,
    has_wonders,
)
from map_maker.terrain.pipeline.planet_ground import GROUND_SOURCES
from map_maker.terrain.pipeline.planet_regional import RegionalParent
from map_maker.terrain.pipeline.world import prepare_world_map, world_from_land

DEFAULT_RASTER_WIDTH = 4096
DEFAULT_PREVIEW_WIDTH = 2048
FINE_MESH_NODES = 400_000  # meshes finer than this get maps of DEFAULT_RASTER_WIDTH
DEFAULT_RIVER_KM2 = 25_000.0


@dataclass(frozen=True)
class PlanetRun:
    """A generated planet with the identities needed to publish it unchanged."""

    base: PlanetBase | None  # None for a planet opened from a build
    result: PlanetResult
    runtime: dict[str, object]
    inputs: dict[str, str | None]  # world, geology and wonder document hashes
    maps: PlanetMaps  # the map themes at the app's width, drawn when first asked for
    base_sha256: str  # identity of the planet without wonders; tiles are cached under it
    opened: OpenedPlanet | None = None  # the build this planet was opened from

    def generated_base(self) -> PlanetBase:
        """The base the wonder pass starts from, which only a generated planet has."""
        if self.base is None:
            raise ValueError(
                "This planet was opened from a build, which does not keep the ground that "
                "wonders are added to. Generate the planet again to change its wonders or "
                "export it."
            )
        return self.base

    def tiles_parent(self) -> RegionalParent:
        """The planet without wonders, which regional tiles are enriched from."""
        if self.opened is not None:
            return self.opened.tiles
        return RegionalParent.tiles_from(self.generated_base().planet)


def input_identity(
    project: WorldProject, geology: WorldGeologyRecipe | None
) -> dict[str, str | None]:
    """Hashes of the canonical input documents of the base planet."""
    return {
        "world_sha256": sha256(canonical_json(world_project_document(project))).hexdigest(),
        "geology_sha256": None if geology is None
        else sha256(canonical_json(geology_document(geology))).hexdigest(),
    }


def base_identity(
    project: WorldProject,
    geology: WorldGeologyRecipe | None,
    settings: PlanetSettings,
    runtime: dict[str, object] | None = None,
) -> str:
    """Identity of a planet without wonders: its inputs, settings and runtime."""
    return sha256(
        canonical_json({
            "inputs": input_identity(project, geology),
            "settings": asdict(settings),
            "runtime": runtime_identity() if runtime is None else runtime,
        })
    ).hexdigest()


def with_names(run: PlanetRun, project: WorldProject) -> PlanetRun:
    """A generated ``run`` under the world and continent names ``project`` has now.

    Names shape nothing on a planet, so this is the planet that generating the renamed
    world gives. ``project`` must be the run's world in everything but its names.
    """
    base = run.generated_base()
    result, was = run.result, run.result.world.project
    if project == was:
        return run
    if ([c.id for c in project.continents] != [c.id for c in was.continents]
            or replace(project, name=was.name, continents=was.continents) != was):
        raise ValueError("The world changed in more than its names; generate the planet again.")
    world = world_from_land(project, result.world.land, result.world.adjustments)
    return replace(
        run,
        base=PlanetBase(replace(base.ground, world=world), replace(base.planet, world=world)),
        result=replace(result, world=world),
        inputs={**run.inputs, **input_identity(project, result.geology)},
        base_sha256=base_identity(project, result.geology, result.settings, run.runtime),
    )


def planet_identity(run: PlanetRun) -> str:
    """Identity of a planet: its build, or in memory its base and its wonders."""
    if run.opened is not None:
        return run.opened.build_sha256
    return sha256(
        canonical_json({
            "base": run.base_sha256,
            "wonder_settings": asdict(run.result.wonder_settings),
            "wonders_sha256": run.inputs["wonders_sha256"],
        })
    ).hexdigest()


def ground_identity(
    project: WorldProject, geology: WorldGeologyRecipe | None, settings: PlanetSettings
) -> str:
    """Identity of a planet's ground: what erosion and climate were given and what ran them.

    Narrower than ``base_identity``: only the sources that can run while a ground is made
    count, so a ground outlives edits to the finishing pass, the sea floor, wonders, maps,
    files and the application layer (ADR-0188).
    """
    return sha256(
        canonical_json({
            "inputs": input_identity(project, geology),
            "settings": asdict(settings),
            "runtime": runtime_identity(GROUND_SOURCES),
            "compiled_kernels": {name: version(name) for name in ("numba", "llvmlite")},
        })
    ).hexdigest()


def _user_cache(name: str) -> Path:
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("XDG_CACHE_HOME")
    root = Path(base) if base else Path.home() / ".cache"
    return root / "map-maker" / name


def user_tile_cache() -> Path:
    """Per-user cache for regional detail tiles of planets that were not exported."""
    return _user_cache("planet-tiles")


def user_ground_cache() -> Path:
    """Per-user cache for the grounds of planet builds asked to reuse theirs."""
    return _user_cache("planet-grounds")


def _check_wonders(project: WorldProject, wonders: WorldWonders | None) -> None:
    if wonders is not None and wonders.world != project:
        raise ValueError("The wonders belong to a different world; open their world.")


def app_map_width(nodes: int) -> int:
    """How wide the app draws a planet's maps: wide enough to show its mesh.

    A map needs two or three pixels per mesh spacing to draw valleys and coasts
    rather than blur them. 2,048 pixels give that up to ``FINE_MESH_NODES``
    (Standard detail is 200,000 nodes, about 2.8 pixels per spacing). Finer
    meshes get the build width; wider maps would cost far more memory (drawing
    4,096-pixel maps already peaks near 5 GB).
    """
    return DEFAULT_RASTER_WIDTH if nodes > FINE_MESH_NODES else DEFAULT_PREVIEW_WIDTH


def generate_planet_run(
    project: WorldProject,
    geology: WorldGeologyRecipe | None,
    settings: PlanetSettings,
    progress: ProgressCallback | None = None,
    *,
    wonder_settings: WonderSettings | None = None,
    wonders: WorldWonders | None = None,
    shown: Sequence[str] = (),
    preview_width: int | None = None,
    river_km2: float = DEFAULT_RIVER_KM2,
    cancellation: CancellationToken | None = None,
    low_memory_ok: bool = False,
    ground_cache: Path | None = None,
) -> PlanetRun:
    """Generate a planet from a world.

    ``shown`` lists map theme labels by preference: the first one the planet has is
    drawn before returning, for the caller to show at once. The other maps are drawn
    when first asked for (``PlanetRun.maps``), ``preview_width`` pixels wide
    (``app_map_width`` by default).

    With ``ground_cache``, a ground kept there by an earlier run of the same inputs,
    settings and pipeline code is taken instead of eroding again, and a ground made here
    is kept there. A kept ground that cannot be read is reported and made again.

    Raises ``NotEnoughMemory`` before any work when the machine has less memory
    available than the planet is expected to need, unless ``low_memory_ok``.
    """
    check_cancelled(cancellation)
    require_memory(
        planet_need(settings.nodes, preview_width or app_map_width(settings.nodes)),
        low_memory_ok=low_memory_ok,
    )
    runtime = runtime_identity()
    if parse_world_svg(project.source.svg, project.source.name) != project.source:
        raise ValueError("World source snapshot and geometry disagree; import again.")
    if geology is not None and geology.world != project:
        raise ValueError("The geology recipe belongs to a different world; open its world.")
    wonder_settings = wonder_settings or WonderSettings()
    _check_wonders(project, wonders)
    world = prepare_world_map(project)
    share = BASE_SHARE if has_wonders(wonder_settings, wonders) else 1.0
    store = None if ground_cache is None else GroundStore(ground_cache)
    key = ground_identity(project, geology, settings)
    ground = None
    if store is not None:
        try:
            ground = store.load(key)
        except ValueError as error:
            if progress is not None:
                progress(0.0, f"{error} Eroding again")
    if ground is None:
        base = generate_base(
            world, settings, geology, progress_part(progress, 0.0, share),
            cancellation=cancellation,
            library=earth_relief() if settings.relief == "stitched" else None,
        )
        if store is not None:
            store.save(key, base.ground)
    else:
        base = base_from_ground(
            ground, progress_part(progress, 0.0, share), cancellation=cancellation
        )
    result = finish_planet(
        base, wonder_settings, wonders, progress_part(progress, share, 1.0),
        cancellation=cancellation,
    )
    maps = PlanetMaps(result, preview_width or app_map_width(settings.nodes), river_km2)
    _draw_shown(maps, shown, progress)
    if runtime_identity() != runtime:
        raise ValueError("Software changed during planet generation; generate again.")
    check_cancelled(cancellation)
    return PlanetRun(
        base, result, runtime,
        {
            **input_identity(project, geology),
            "wonders_sha256": None if wonders is None else wonders_sha256(wonders),
        },
        maps, base_identity(project, geology, settings, runtime),
    )


def apply_wonders(
    run: PlanetRun,
    wonder_settings: WonderSettings,
    wonders: WorldWonders | None,
    progress: ProgressCallback | None = None,
    *,
    shown: Sequence[str] = (),
    preview_width: int | None = None,
    river_km2: float = DEFAULT_RIVER_KM2,
    cancellation: CancellationToken | None = None,
) -> PlanetRun:
    """``run``'s base planet with these wonders: the wonder pass only (ADR-0097).

    ``shown`` is as for ``generate_planet_run``; maps keep ``run``'s width unless
    ``preview_width`` is given.
    """
    if runtime_identity() != run.runtime:
        raise ValueError("Software changed since the planet was generated; generate again.")
    _check_wonders(run.result.world.project, wonders)
    result = finish_planet(
        run.generated_base(), wonder_settings, wonders, progress, cancellation=cancellation
    )
    maps = PlanetMaps(result, preview_width or run.maps.width, river_km2)
    _draw_shown(maps, shown, progress)
    check_cancelled(cancellation)
    return PlanetRun(
        run.base, result, run.runtime,
        {**run.inputs, "wonders_sha256": None if wonders is None else wonders_sha256(wonders)},
        maps, run.base_sha256,
    )


def open_planet_run(
    path: Path,
    progress: ProgressCallback | None = None,
    *,
    shown: Sequence[str] = (),
    preview_width: int | None = None,
    river_km2: float = DEFAULT_RIVER_KM2,
    cancellation: CancellationToken | None = None,
    low_memory_ok: bool = False,
) -> PlanetRun:
    """The planet of a completed build, to look at and zoom into without generating it.

    ``shown``, ``preview_width`` and ``low_memory_ok`` are as for
    ``generate_planet_run``. The build's own map pictures are used when they are wide
    enough. Its wonders cannot be changed (``PlanetRun.generated_base``).
    """
    if progress is not None:
        progress(0.1, "Checking and reading the planet build")
    stored = stored_maps(path)
    width = preview_width or max(app_map_width(stored.nodes), stored.width)
    pictures = stored.files if stored.width == width else {}
    first = next((label for label in shown if label in THEME_BY_LABEL), None)
    require_memory(
        open_need(stored.nodes, 0 if first is None or first in pictures else width),
        low_memory_ok=low_memory_ok,
    )
    opened = read_planet_result(path)
    check_cancelled(cancellation)
    result = opened.result
    maps = PlanetMaps(result, width, river_km2, pictures)
    _draw_shown(maps, shown, progress)
    check_cancelled(cancellation)
    return PlanetRun(
        None, result, opened.runtime, opened.inputs, maps, opened.base_sha256, opened
    )


def _draw_shown(
    maps: PlanetMaps, shown: Sequence[str], progress: ProgressCallback | None
) -> None:
    label = next((label for label in shown if label in maps.labels), None)
    if label is not None:
        if progress is not None:
            progress(1.0, "Drawing the map")
        maps.draw(label)


def map_themes(maps: Sequence[str] | None) -> frozenset[str] | None:
    """The map images a build is to write, checked; ``None`` stands for all of them."""
    if maps is None:
        return None
    known = [theme.id for theme in THEMES]
    unknown = sorted(set(maps) - set(known))
    if unknown:
        raise ValueError(
            f"Unknown map: {', '.join(unknown)}. Choose from {', '.join(known)}."
        )
    return frozenset(maps)


def export_planet(
    run: PlanetRun,
    destination: Path,
    *,
    width: int = DEFAULT_RASTER_WIDTH,
    river_km2: float = DEFAULT_RIVER_KM2,
    maps: Sequence[str] | None = None,
    cancellation: CancellationToken | None = None,
) -> Path:
    """Publish ``run`` as a new build.

    ``maps`` names the map images to write beside the relief (theme ids, as for
    views); by default every map the planet has. The planet and its data files are the
    same either way, so a build made to be measured can leave the other maps out.
    """
    themes = map_themes(maps)
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Planet destination already exists: {destination}")
    if not river_km2 > 0:
        raise ValueError("River threshold must be a positive area in km².")

    base = run.generated_base()

    def verify() -> None:
        check_cancelled(cancellation)
        if runtime_identity() != run.runtime:
            raise ValueError("Software changed after planet generation; generate again.")

    return write_planet_build(
        run.result, run.runtime, run.inputs, destination, base=base.planet,
        base_sha256=run.base_sha256, width=width, river_km2=river_km2, verify=verify,
        themes=themes, glaciated=base.ground.glaciated,
    )


def build_planet(
    world_path: Path,
    destination: Path,
    geology_path: Path | None = None,
    settings: PlanetSettings | None = None,
    *,
    wonders_path: Path | None = None,
    wonder_settings: WonderSettings | None = None,
    width: int = DEFAULT_RASTER_WIDTH,
    river_km2: float = DEFAULT_RIVER_KM2,
    maps: Sequence[str] | None = None,
    progress: ProgressCallback | None = None,
    cancellation: CancellationToken | None = None,
    low_memory_ok: bool = False,
    ground_cache: Path | None = None,
) -> Path:
    """Generate and publish a new planet build; the destination must not exist.

    ``maps`` is as for ``export_planet`` and ``ground_cache`` as for
    ``generate_planet_run``. Raises ``NotEnoughMemory`` before anything is
    read or written when the machine has less memory available than the build is
    expected to need, unless ``low_memory_ok``.
    """
    themes = map_themes(maps)  # a wrong name fails here, not after the planet is made
    if destination.exists() or destination.is_symlink():
        raise FileExistsError(f"Planet destination already exists: {destination}")
    if not river_km2 > 0:
        raise ValueError("River threshold must be a positive area in km².")
    check_cancelled(cancellation)
    settings = settings or PlanetSettings()
    # The maps are drawn once, at ``width``, as they are written.
    require_memory(
        planet_need(
            settings.nodes, width,
            relief_only=themes is not None and themes <= {RELIEF_THEME},
        ),
        low_memory_ok=low_memory_ok,
    )
    files = {
        path: file_sha256(path)
        for path in (world_path, geology_path, wonders_path) if path is not None
    }
    run = generate_planet_run(
        read_world_project(world_path),
        None if geology_path is None else read_geology(geology_path)[0],
        settings, progress,
        wonder_settings=wonder_settings,
        wonders=None if wonders_path is None else read_wonders(wonders_path)[0],
        river_km2=river_km2, cancellation=cancellation, low_memory_ok=True,  # checked above
        ground_cache=ground_cache,
    )
    for path, digest in files.items():
        if file_sha256(path) != digest:
            raise ValueError(f"{path.name} changed during planet generation; generate again.")
    return export_planet(
        run, destination, width=width, river_km2=river_km2, maps=maps,
        cancellation=cancellation,
    )
