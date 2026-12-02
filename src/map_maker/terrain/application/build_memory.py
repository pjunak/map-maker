"""Memory a planet or regional build needs, checked before it starts.

A build that needs more memory than the machine has free does not fail: it pages for
half an hour. So a build asks for its estimate first and refuses when less memory is
available than that, unless the caller says to go ahead anyway. When the machine's
available memory cannot be read, the check is skipped.

The planet estimate is fitted to the peak committed memory of real builds (Windows,
Python 3.14, `world planet` of examples/world/four-shores with its geology, default
settings, every map; docs/research/2026-12-02-planet-build-memory.md; peak GiB):

- 50,000 nodes: 5.54 GiB with 4,096 px maps, 1.87 GiB with 2,048 px maps;
- 200,000 nodes: 5.69 and 2.01 GiB;
- 800,000 nodes: 6.23 GiB (4,096 px);
- 1,600,000 nodes: 6.97 GiB (4,096 px);
- 3,200,000 nodes: 8.43 GiB (4,096 px).

Peak memory is a base that grows with the area of the maps drawn, plus a mesh part that
is linear in the node count; the fit lies within 0.01 GiB of every measured build.
Climate passes, duration and geology did not vary and are not modelled, and a recipe
with drawn ranges, rivers and lakes was not measured. ``MARGIN`` covers that and other
programs' growth during the build. At 3.2 million nodes the estimate is about 10 GiB.

Regional builds (level 1, `world region --workers 1`, six and 27 tiles on the same three
planets; peak GiB):

- 50,000 nodes: 1.28 GiB with 6 tiles, 1.89 GiB with 27;
- 200,000 nodes: 1.36 and 1.96 GiB;
- 800,000 nodes: 1.67 and 2.28 GiB.

Each tile adds 0.029 GiB and each million nodes 0.52 GiB. With four tile processes at
800,000 nodes and 27 tiles the whole process tree peaked at about 3.0 GiB; each tile
process holds the parent planet, estimated at 0.4 GiB per million nodes (the planet pickled
for a worker is 1.3 GB at 3.2 million nodes). Trust it for level 1 on planets up to 800,000
nodes with one or a few processes. Levels 2 and 3, which also hold the coarser tiles,
planets above 800,000 nodes and more than four processes were not measured.
"""

from dataclasses import dataclass

from map_maker.terrain.adapters.available_memory import available_memory_bytes

GIB = 2**30
MARGIN = 1.2

# Planet: GiB = BASE + PER_MEGAPIXEL * (width / 1000)^2 + PER_MILLION_NODES * n, with n in
# millions of nodes.
_PLANET_BASE_GIB = 0.595
_PLANET_PER_MEGAPIXEL_GIB = 0.292
_PLANET_PER_MILLION_NODES_GIB = 0.917
# Region: GiB = BASE + PER_MILLION_NODES * n + PER_TILE * tiles + workers * PER_WORKER * n.
_REGION_BASE_GIB = 1.08
_REGION_PER_MILLION_NODES_GIB = 0.52
_REGION_PER_TILE_GIB = 0.029
_REGION_PER_WORKER_MILLION_NODES_GIB = 0.4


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


def planet_memory_bytes(nodes: int, map_width: int) -> int:
    """Expected peak memory of a planet build with ``nodes`` mesh nodes that draws maps
    ``map_width`` pixels wide."""
    millions = nodes / 1e6
    megapixels = (map_width / 1000) ** 2
    gib = (
        _PLANET_BASE_GIB + _PLANET_PER_MEGAPIXEL_GIB * megapixels
        + _PLANET_PER_MILLION_NODES_GIB * millions
    )
    return round(gib * MARGIN * GIB)


def region_memory_bytes(nodes: int, tiles: int, workers: int) -> int:
    """Expected peak memory of a regional build on a planet of ``nodes`` mesh nodes that
    uses ``tiles`` tiles and ``workers`` tile processes (one works in the build itself)."""
    millions = nodes / 1e6
    children = min(workers, tiles)
    gib = (
        _REGION_BASE_GIB + _REGION_PER_MILLION_NODES_GIB * millions
        + _REGION_PER_TILE_GIB * tiles
        + (children * _REGION_PER_WORKER_MILLION_NODES_GIB * millions if children > 1 else 0.0)
    )
    return round(gib * MARGIN * GIB)


@dataclass(frozen=True)
class MemoryNeed:
    """What a build needs, and what to suggest when the machine cannot give it."""

    task: str
    needed: int
    advice: str


def planet_need(nodes: int, map_width: int) -> MemoryNeed:
    return MemoryNeed(
        "planet build", planet_memory_bytes(nodes, map_width),
        "choose a smaller build (fewer nodes or narrower maps)",
    )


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
