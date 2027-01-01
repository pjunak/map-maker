"""Memory a planet or regional build needs, checked before it starts.

A build that needs more memory than the machine has free does not fail: it pages for
half an hour. So a build asks for its estimate first and refuses when less memory is
available than that, unless the caller says to go ahead anyway. When the machine's
available memory cannot be read, the check is skipped.

The planet estimate is fitted to the peak committed memory of real builds (Windows,
Python 3.14, `world planet` of examples/world/four-shores with its geology, default
settings, every map; docs/research/engineering/2026-12-02-planet-build-memory.md; peak GiB):

- 50,000 nodes: 5.54 GiB with 4,096 px maps, 1.87 GiB with 2,048 px maps;
- 200,000 nodes: 5.69 and 2.01 GiB;
- 800,000 nodes: 6.23 GiB (4,096 px);
- 1,600,000 nodes: 6.97 GiB (4,096 px);
- 3,200,000 nodes: 8.43 GiB (4,096 px).

Drawing and saving the maps needs a base that grows with the area of the maps, plus a mesh
part that is linear in the node count; the fit lies within 0.01 GiB of each of these builds.

A build that writes only the relief (``--maps relief``) holds less while drawing: 3.7 GiB
at 200,000 nodes, 4.40 at 800,000 and 6.75 at 3,200,000, all with 4,096 px maps
(docs/world-planet.md;
docs/research/sea-and-coast/2026-12-05-sea-depth-refit-and-relief-v68-builds.md).
Measured again on 2026-12-30 (four-shores and its geology): 200,000 nodes 3.80 GiB with
4,096 px maps and 1.51 with 2,048 px; 800,000 nodes with every map at 2,048 px 2.57.
Its fit covers these from above. Any other choice of maps is estimated as every map.

Before it draws, a build has to make the planet. That peak does not follow the maps: it is
the mesh stage, 5.9 to 6.0 GiB at 3,200,000 nodes, and decides the estimate of a large
build with narrow maps.

Climate passes, duration and geology did not vary and are not modelled. One drawn range
on Aethelara took 8.7 GiB at 3.2 million nodes; drawn rivers and lakes and stitched relief
with every map were not measured. ``MARGIN`` covers that and other programs' growth during
the build. At 3.2 million nodes with 4,096 px maps the estimate is
about 10 GiB with every map and 8 GiB with the relief only.

Regional builds (level 1, `world region`, 1,024 px, peak committed GiB of the whole
process tree; docs/research/regional-maps/2026-12-03-regional-window-memory.md):

- 200,000 nodes, one process: 2.29 GiB with 4 tiles, 2.38 with 5, 2.10 with 11;
- 3,200,000 nodes, one process: 3.95 GiB with 5 tiles;
- two tile processes: 2.34 GiB at 200,000 nodes and 4.75 GiB at 3,200,000 (5 tiles).

In one process the peak is a moment of blending the window: a base, 0.52 GiB per million
nodes and (from earlier builds of 6 and 27 tiles) 0.029 GiB per tile. With tile processes
the build must also fit while they work: the build itself then holds 0.5 GiB and 0.45 GiB
per million nodes, and each tile process 0.73 GiB and 0.21 GiB per million nodes (0.77 GiB
at 200,000 nodes, 1.40 GiB at 3,200,000). The processes share one copy of the parent
planet. More than two processes, and levels 2 and 3, which also hold the coarser tiles,
were not measured.
"""

from dataclasses import dataclass

from map_maker.terrain.adapters.available_memory import available_memory_bytes

GIB = 2**30
MARGIN = 1.2

# Planet, while the maps are drawn: GiB = BASE + PER_MEGAPIXEL * (width / 1000)^2
# + PER_MILLION_NODES * n, with n in millions of nodes.
_PLANET_BASE_GIB = 0.595
_PLANET_PER_MEGAPIXEL_GIB = 0.292
_PLANET_RELIEF_PER_MEGAPIXEL_GIB = 0.19
_PLANET_PER_MILLION_NODES_GIB = 0.917
# Planet, while it is made: GiB = BASE + PER_MILLION_NODES * n.
_PLANET_MAKING_BASE_GIB = 0.6
_PLANET_MAKING_PER_MILLION_NODES_GIB = 1.7
# Region, while the window is blended: GiB = BASE + PER_MILLION_NODES * n + PER_TILE * tiles.
_REGION_BASE_GIB = 2.15
_REGION_PER_MILLION_NODES_GIB = 0.52
_REGION_PER_TILE_GIB = 0.029
# Region, while tile processes work: the build itself, and each process.
_REGION_WAITING_BASE_GIB = 0.5
_REGION_WAITING_PER_MILLION_NODES_GIB = 0.45
_REGION_WORKER_BASE_GIB = 0.73
_REGION_WORKER_PER_MILLION_NODES_GIB = 0.21


class NotEnoughMemory(RuntimeError):
    """The machine has less memory available than a build is expected to need."""

    def __init__(self, task: str, needed: int, available: int, advice: str) -> None:
        self.task = task
        self.needed = needed
        self.available = available
        super().__init__(
            f"This {task} needs about {needed / GIB:.1f} GiB of memory, but only "
            f"{available / GIB:.1f} GiB is available. Close other programs, {advice}, or go "
            "ahead anyway; the computer may then stall while it pages."
        )


def _drawing_gib(nodes: int, map_width: int, relief_only: bool) -> float:
    per_megapixel = (
        _PLANET_RELIEF_PER_MEGAPIXEL_GIB if relief_only else _PLANET_PER_MEGAPIXEL_GIB
    )
    return (
        _PLANET_BASE_GIB + per_megapixel * (map_width / 1000) ** 2
        + _PLANET_PER_MILLION_NODES_GIB * nodes / 1e6
    )


def planet_memory_bytes(nodes: int, map_width: int, *, relief_only: bool = False) -> int:
    """Expected peak memory of a planet build with ``nodes`` mesh nodes that draws maps
    ``map_width`` pixels wide, every map or ``relief_only``."""
    making = _PLANET_MAKING_BASE_GIB + _PLANET_MAKING_PER_MILLION_NODES_GIB * nodes / 1e6
    return round(max(making, _drawing_gib(nodes, map_width, relief_only)) * MARGIN * GIB)


def region_memory_bytes(nodes: int, tiles: int, workers: int) -> int:
    """Expected peak memory of a regional build on a planet of ``nodes`` mesh nodes that
    uses ``tiles`` tiles and ``workers`` tile processes (one works in the build itself)."""
    millions = nodes / 1e6
    children = min(workers, tiles)
    gib = (
        _REGION_BASE_GIB + _REGION_PER_MILLION_NODES_GIB * millions
        + _REGION_PER_TILE_GIB * tiles
    )
    if children > 1:
        each = _REGION_WORKER_BASE_GIB + _REGION_WORKER_PER_MILLION_NODES_GIB * millions
        waiting = _REGION_WAITING_BASE_GIB + _REGION_WAITING_PER_MILLION_NODES_GIB * millions
        gib = max(gib, waiting + children * each)
    return round(gib * MARGIN * GIB)


def fitting_workers(nodes: int, tiles: int, most: int) -> int:
    """The most tile processes, up to ``most``, that the available memory has room for.

    One when not even two fit, and ``most`` when the available memory is unknown. A
    build left to choose takes this many, so it is slower when memory is short instead
    of refused or paging.
    """
    available = available_memory_bytes()
    if available is None:
        return most
    for workers in range(min(most, tiles), 1, -1):
        if region_memory_bytes(nodes, tiles, workers) <= available:
            return workers
    return 1


@dataclass(frozen=True)
class MemoryNeed:
    """What a build needs, and what to suggest when the machine cannot give it."""

    task: str
    needed: int
    advice: str


def planet_need(nodes: int, map_width: int, *, relief_only: bool = False) -> MemoryNeed:
    return MemoryNeed(
        "planet build", planet_memory_bytes(nodes, map_width, relief_only=relief_only),
        "choose a smaller build (fewer nodes or narrower maps)",
    )


def open_need(nodes: int, map_width: int) -> MemoryNeed:
    """Opening a stored planet and drawing maps ``map_width`` wide, 0 when the map it
    shows is stored too. Reading 3,200,000 nodes peaked at 3.97 GiB and drawing a map of
    them 4,096 pixels wide at 7.88 (2026-12-29), within what a build of them needs."""
    needed = round(_drawing_gib(nodes, map_width, False) * MARGIN * GIB)
    return MemoryNeed("planet opening", needed, "open a smaller planet")


def region_need(nodes: int, tiles: int, workers: int) -> MemoryNeed:
    return MemoryNeed(
        "regional build", region_memory_bytes(nodes, tiles, workers),
        "choose a smaller window or fewer tile processes",
    )


def require_memory(need: MemoryNeed, *, low_memory_ok: bool = False) -> None:
    """Raise ``NotEnoughMemory`` when less memory is available than ``need``.

    Nothing is raised with ``low_memory_ok`` or when the available memory is unknown.
    """
    if low_memory_ok:
        return
    available = available_memory_bytes()
    if available is not None and available < need.needed:
        raise NotEnoughMemory(need.task, need.needed, available, need.advice)
