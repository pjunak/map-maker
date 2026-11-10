# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Lakes smaller than the planet mesh holds, for regional maps (ADR-0126).

The planet's lakes fill depressions of at least two mesh nodes, a few hundred
square kilometres on a 3.2 million-node world. Earth's land holds about ten
natural lakes of 0.1-1 km² per 1,000 km² (HydroLAKES), most of them in cool,
flat, wet lowlands: glacial lake districts and thermokarst plains.

* **Density.** Lakes of 0.1-1 km² per km² follow Earth's: a curve of
  warmest-quarter temperature, times relief (the elevation's spread over about
  30 km) to the power -0.66 and wetness (P/PET) to the power 1.06, fitted by
  Poisson regression on half-degree cells. Ice sheets hold none.
* **Districts.** Earth's lake districts are patchy (the typical cell holds a
  quarter of the mean); the density is scaled by the planet's own lake
  districts (``lake_districts``), so small lakes gather where its glacial scour
  does, and the planet keeps its number of lakes.
* **Sizes.** Each tenfold larger class holds 7.5 times fewer lakes at 0.1-1 km²
  and 12 times fewer above; within a class, areas follow the same power law.
  Mean depth grows from 3 m at 0.1 km².
* **Sites.** Each class has world-fixed cells, four of its largest lakes in
  area; a cell holds a lake with the probability its density gives, at a node
  hashed into it. Every window finds the same sites.
* **Basins.** Each site is a paraboloid basin of twice the lake's mean depth,
  elongated along a slowly turning direction (lakes of a district share the
  ice's grain), with shores bent and warped by noise. It is carved down to the
  lowest ground of its footprint, by at most three basin depths, so on gentle
  ground the lake fills it; on steeper ground it holds a smaller lake in the
  footprint's low part. A map digs the basins into its relief and its water
  balance fills them.

A level draws the classes whose smallest lake is at least a fifth of its
spacing across, so nested maps share every lake the coarser one draws.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from math import pi, sqrt

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_forcing import land_smoother
from map_maker.terrain.pipeline.planet_grid import SPACING_PER_RADIUS, WorldGrid, hashed_uniform
from map_maker.terrain.pipeline.planet_lakes import lake_districts
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import fbm3

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

SMALL_LAKE_STAGE = "regional.small-lakes"

# Earth (HydroLAKES 1.0 natural lakes, WorldClim 2.1; 2026-11-10 report): lakes of
# 0.1-1 km² per 1,000 km² at relief 50 m and P/PET 1, by warmest-quarter temperature.
WARM_KNOTS_C = (2.0, 8.0, 11.0, 14.0, 17.0, 20.0, 23.0, 26.0, 30.0)
LAKES_PER_1000_KM2 = (3.6, 46.0, 29.0, 16.0, 5.9, 5.1, 2.9, 1.2, 2.3)
RELIEF_REFERENCE_M = 50.0
RELIEF_EXPONENT = -0.66
ARIDITY_EXPONENT = 1.06
ARIDITY_RANGE = (0.02, 1.5)
RELIEF_SMOOTHING_M = 32e3  # diffusion length of the relief's mean, about a half-degree cell
# Lake districts: the density's log spreads this much across them (Earth's
# half-degree cells spread 1.8 about the fit); the planet keeps its number of lakes.
DISTRICT_SPREAD = 4.0
# Classes: smallest area (km²) and count against lakes of 0.1-1 km².
CLASS_KM2 = (0.01, 0.1, 1.0, 10.0)
CLASS_SHARE = (7.5, 1.0, 0.133, 0.0108)
CELL_LAKES = 4.0  # a class's cell is this many of its largest lakes in area
MEAN_DEPTH_M = 3.0  # at 0.1 km²
DEPTH_EXPONENT = 0.15
LEVEL_SHARE = 0.2  # a level draws lakes at least this share of its spacing across
SHORE_WARP = (0.35, 0.4, 0.45, 0.55)  # shore irregularity by class
BEND = 0.35  # shores and axes bend by this share of a lake's radius
MAX_ELONGATION = 3.5
# A basin is carved down to the lowest ground of its footprint, by at most this
# many basin depths, so on gentle ground the lake fills its footprint; the carving
# fades over the outer CARVE_TAPER of the footprint (in squared radius).
CARVE_DEPTHS = 3.0
CARVE_TAPER = 0.3


def small_lake_density(
    mesh: SphereMesh,
    land: B,
    elevation_m: F64,
    warm_c: F64,
    precipitation_mm: F64,
    pet_mm: F64,
    ice_m: F64 | None,
    forcing_seed: int,
) -> F64:
    """Lakes of 0.1-1 km² per km² at each node (0 off land and under ice)."""
    # Coarse meshes take the spread over their nearest neighbours at least.
    smooth = land_smoother(mesh, land, max(RELIEF_SMOOTHING_M, 1.5 * mesh.spacing_m))
    ground = np.where(land, elevation_m, 0.0)
    mean = smooth(ground)
    relief = np.sqrt(np.maximum(smooth(ground * ground) - mean * mean, 0.0))
    aridity = np.clip(precipitation_mm / np.maximum(pet_mm, 1.0), *ARIDITY_RANGE)
    per_1000 = np.exp(np.interp(warm_c, WARM_KNOTS_C, np.log(LAKES_PER_1000_KM2)))
    density = (
        per_1000 / 1000
        * (np.maximum(relief, 5.0) / RELIEF_REFERENCE_M) ** RELIEF_EXPONENT
        * aridity**ARIDITY_EXPONENT
    )
    if ice_m is not None:
        density = np.where(ice_m > 0, 0.0, density)
    density = np.where(land, density, 0.0)
    # Districts gather the planet's lakes without changing their number.
    spread = np.exp(DISTRICT_SPREAD * lake_districts(mesh.xyz, forcing_seed))
    total = float(np.sum(density * mesh.area_m2))
    gathered = float(np.sum(density * spread * mesh.area_m2))
    return density * spread * (total / gathered if gathered > 0 else 1.0)


def level_classes(spacing_m: float) -> tuple[int, ...]:
    """The classes a level of ``spacing_m`` draws."""
    return tuple(
        k for k, km2 in enumerate(CLASS_KM2) if sqrt(km2 * 1e6) >= LEVEL_SHARE * spacing_m
    )


@dataclass(frozen=True)
class LakeSites:
    """Basins of lakes below the planet mesh around a window."""

    xyz: F64  # centre unit vectors
    radius_m: F64  # the radius of a circle of the lake's area
    depth_m: F64  # basin depth at the centre
    axis: F64  # unit tangent of each basin's long axis
    elongation: F64  # long over short axis
    kind: NDArray[np.int64]  # class


def lake_sites(
    density_at: Callable[[F64], F64],
    centre: F64,
    reach_m: float,
    spacing_m: float,
    planet_m: float,
    seed: int,
) -> LakeSites:
    """The sites within ``reach_m`` of ``centre`` (plus a basin) of a level's classes.

    ``density_at(xyz)`` gives lakes of 0.1-1 km² per km² at unit vectors.
    """
    parts: list[tuple[F64, F64, F64, F64, F64, NDArray[np.int64]]] = []
    centre = centre / np.linalg.norm(centre)
    for k in level_classes(spacing_m):
        smallest = CLASS_KM2[k] * 1e6
        cell_m = sqrt(CELL_LAKES * 10 * smallest)
        grid = WorldGrid(
            max(1, round(SPACING_PER_RADIUS * planet_m / cell_m)), planet_m, seed + 7919 * k
        )
        largest_radius = sqrt(10 * smallest / pi) * sqrt(MAX_ELONGATION) * 1.5
        rho = min((reach_m + largest_radius) / planet_m, 0.6)
        face, i, j, xyz = grid.within(centre, rho)
        if not len(xyz):
            continue
        key = grid.ids(face, i, j).astype(np.uint64) ^ np.uint64(seed % 2**64)
        expected = (
            density_at(xyz) * CLASS_SHARE[k]
            * grid.cell_area_m2(i, j) / 1e6
        )
        held = hashed_uniform(key, 11 + k) < np.minimum(expected, 1.0)
        if not held.any():
            continue
        key, xyz = key[held], xyz[held]
        # Areas follow N(>A) ~ 1/A within the decade.
        area = smallest / (1 - 0.9 * hashed_uniform(key, 21 + k))
        radius = np.sqrt(area / pi)
        depth = 2 * MEAN_DEPTH_M * (area / 1e5) ** DEPTH_EXPONENT
        elongation = 1 + (MAX_ELONGATION - 1) * hashed_uniform(key, 31 + k) ** 2
        # A district's lakes share a grain that turns slowly over the planet.
        turn = pi * fbm3(xyz, seed + 41, 2, 6.0) + 0.6 * (hashed_uniform(key, 51 + k) - 0.5)
        east, north = _tangents(xyz)
        axis = np.cos(turn)[:, None] * east + np.sin(turn)[:, None] * north
        parts.append((xyz, radius, depth, axis, elongation, np.full(len(xyz), k)))
    if not parts:
        return LakeSites(
            np.zeros((0, 3)), np.zeros(0), np.zeros(0), np.zeros((0, 3)), np.zeros(0),
            np.zeros(0, dtype=np.int64),
        )
    return LakeSites(*(np.concatenate(column) for column in zip(*parts, strict=True)))


def basin_depth(
    points: F64, sites: LakeSites, planet_m: float, seed: int, ground_m: F64 | None = None
) -> F64:
    """Depth (m, >= 0) of the sites' basins at unit vectors ``points``.

    ``ground_m`` is the relief at ``points`` the basins are carved into (None: none).
    """
    depth = np.zeros(len(points))
    if not len(sites.xyz) or not len(points):
        return depth
    tree = KDTree(points)
    for k in (int(k) for k in np.unique(sites.kind)):
        mine = np.flatnonzero(sites.kind == k)
        reach = sites.radius_m[mine] * sqrt(MAX_ELONGATION) * (1.6 + BEND)
        found = tree.query_ball_point(sites.xyz[mine], 2 * np.sin(reach / planet_m / 2), workers=-1)
        sizes = np.fromiter((len(f) for f in found), dtype=np.int64, count=len(found))
        if not sizes.sum():
            continue
        at = np.concatenate([np.asarray(f, dtype=np.int64) for f in found])
        site = np.repeat(mine, sizes)
        p = points[at]
        r = sites.radius_m[site]
        # Shores bend and wander with noise at about half the class's lake size.
        frequency = planet_m / (0.5 * sqrt(CLASS_KM2[k] * 1e6 * sqrt(10)))
        offset = (p - sites.xyz[site]) * planet_m
        along = np.einsum("ij,ij->i", offset, sites.axis[site])
        along = along + BEND * r * fbm3(p, seed + 71 + k, 2, frequency)
        normal = np.cross(sites.xyz[site], sites.axis[site])
        across = np.einsum("ij,ij->i", offset, normal)
        across = across + BEND * r * fbm3(p, seed + 81 + k, 2, frequency)
        stretch = np.sqrt(sites.elongation[site])
        warp = np.exp(2 * SHORE_WARP[k] * fbm3(p, seed + 61 + k, 3, frequency))
        q = ((along / (r * stretch)) ** 2 + (across * stretch / r) ** 2) * warp * warp
        held = q < 1
        at, site, q = at[held], site[held], q[held]
        basin = sites.depth_m[site] * (1 - q)
        if ground_m is not None:
            lowest = np.full(len(sites.xyz), np.inf)
            np.minimum.at(lowest, site, ground_m[at])
            carve = np.clip(ground_m[at] - lowest[site], 0.0, CARVE_DEPTHS * sites.depth_m[site])
            basin = basin + carve * np.clip((1 - q) / CARVE_TAPER, 0.0, 1.0)
        np.maximum.at(depth, at, basin)
    return depth


def _tangents(xyz: F64) -> tuple[F64, F64]:
    east = np.cross([0.0, 0.0, 1.0], xyz)
    norm = np.linalg.norm(east, axis=1, keepdims=True)
    east = np.where(norm > 1e-9, east / np.maximum(norm, 1e-12), np.array([0.0, 1.0, 0.0]))
    return east, np.cross(xyz, east)

