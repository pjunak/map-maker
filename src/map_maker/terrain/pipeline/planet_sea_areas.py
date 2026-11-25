# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Authored sea areas on the planet mesh and the weights they blend with (ADR-0182).

Each water node belongs to one resolved sea region (``pipeline.world_geology.resolve_seas``).
Every area's weight is 1 inside it and falls to 0 across its transition, half inside
and half outside, by graph distance through water from its edge; the coast is not an
edge. Weights of all areas, the ocean default included, are normalised to sum to 1 at
every water node. Land nodes belong to no area and carry no weight.
"""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import shapely
from numpy.typing import NDArray

from map_maker.terrain.domain.sea_floor import SeaProfile
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.pipeline.planet_forcing import node_source_xy
from map_maker.terrain.pipeline.planet_kernels import multi_source_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.world_geology import SeaRegion

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]


@dataclass(frozen=True, slots=True)
class SeaAreas:
    """Sea profiles on the mesh: which water nodes each governs and its blend weights.

    ``nodes[a]`` lists the water nodes where area ``a`` has weight and ``weights[a]``
    its normalised weight there (1 where no other area reaches).
    """

    ids: tuple[str, ...]
    names: tuple[str, ...]
    profiles: tuple[SeaProfile, ...]
    area_km2: tuple[float, ...]
    region: I64  # area index of each water node; -1 on land
    nodes: tuple[I64, ...]
    weights: tuple[F64, ...]

    def blend(self, values: Sequence[float | F64], outside: F64) -> F64:
        """``sum(w_a * values[a])`` on water nodes; ``outside`` on land.

        A value is a number or a field over every node.
        """
        total = np.zeros(len(self.region))
        for nodes, weight, value in zip(self.nodes, self.weights, values, strict=True):
            total[nodes] += weight * (value if isinstance(value, (int, float)) else value[nodes])
        return np.where(self.region >= 0, total, outside)

    def weight(self, area: int) -> F64:
        """Area ``area``'s normalised weight at every node."""
        field = np.zeros(len(self.region))
        field[self.nodes[area]] = self.weights[area]
        return field


def sea_regions_on_mesh(
    frame: WorldFrame, regions: Sequence[SeaRegion], mesh: SphereMesh, land: B
) -> I64:
    """Area index of each water node; the last region (the ocean default) takes the rest."""
    x, y = node_source_xy(frame, mesh)
    water = ~land
    region = np.full(mesh.size, -1, dtype=np.int64)
    for index, item in enumerate(regions[:-1]):
        shapely.prepare(item.geometry)
        inside = water & (region < 0) & np.asarray(shapely.contains_xy(item.geometry, x, y))
        region[inside] = index
    region[water & (region < 0)] = len(regions) - 1
    return region


def _smoothstep(x: F64, a: float, b: float) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _edge_distance(mesh: SphereMesh, src: I64, side: B, edges: B) -> F64:
    """Distance (m) within ``side`` from the midpoints of ``edges``, which leave it."""
    seed = np.full(mesh.size, np.inf)
    np.minimum.at(seed, src[edges], 0.5 * mesh.length_m[edges])
    seeds = np.flatnonzero(np.isfinite(seed))
    length = np.where(side[src] & side[mesh.nbr], mesh.length_m, np.inf)
    return multi_source_distance(seeds, seed[seeds], mesh.ptr, mesh.nbr, length)


def sea_areas(
    mesh: SphereMesh,
    region: I64,
    regions: Sequence[SeaRegion],
) -> SeaAreas:
    """Normalised blend weights of the areas that ``region`` assigns on the mesh.

    The signed distance from an area's edge runs through water only and is measured
    from the midpoints of the edges that cross it, positive inside, so a node never
    gives its own area a weight below one half and the sum is never zero.
    """
    water = region >= 0
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    wet = water[src] & water[mesh.nbr]
    raw: list[tuple[I64, F64]] = []
    total = np.zeros(mesh.size)
    for index, item in enumerate(regions):
        inside = region == index
        if not inside.any():
            raw.append((np.zeros(0, dtype=np.int64), np.zeros(0)))
            continue
        outside = water & ~inside
        crossing = wet & inside[src] & outside[mesh.nbr]
        signed = np.where(inside, np.inf, -np.inf)
        if crossing.any():
            back = wet & outside[src] & inside[mesh.nbr]
            into = _edge_distance(mesh, src, inside, crossing)
            away = _edge_distance(mesh, src, outside, back)
            signed = np.where(inside, into, -away)
        transition = item.profile.transition_m
        weight = np.where(water, _smoothstep(signed, -transition / 2, transition / 2), 0.0)
        nodes = np.flatnonzero(weight > 0)
        raw.append((nodes, weight[nodes]))
        total[nodes] += weight[nodes]
    return SeaAreas(
        tuple(r.id for r in regions),
        tuple(r.name for r in regions),
        tuple(r.profile for r in regions),
        tuple(r.area_km2 for r in regions),
        np.where(water, region, -1),
        tuple(nodes for nodes, _ in raw),
        tuple(weight / total[nodes] for nodes, weight in raw),
    )
