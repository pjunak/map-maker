# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Instances on maps (ADR-0169): symbol points in map pixels and single trees.

Symbols of every kind stand on the points of their own instance stream, so a
place gets the same symbols on every map of one zoom, and a coarser zoom draws a
part of a finer one's. A map's budget is one symbol per spacing squared of its
pixels; on the world map, whose pixels shrink towards the poles, it is set by
their ground area up to 60 degrees of latitude.

Single trees are drawn only on local maps fine enough to show crowns, at the
density of the local level's tree cover, as crowns whose share of each pixel
replaces the tree cover in the atlas colours.
"""

from dataclasses import dataclass
from math import ceil, pi

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.adapters.map_parchment import Places, SymbolPoints
from map_maker.terrain.pipeline.planet_instances import TREES, Stream, instances
from map_maker.terrain.pipeline.planet_patch import forward_aeqd, inverse_aeqd

type F64 = NDArray[np.float64]

SYMBOL_LEVEL = 22  # finest symbol spacing: about 2 m, under a pixel of the finest maps
WORLD_BUDGET_LATITUDE_DEG = 60.0
TREES_PER_M2 = 300 / 1e4  # the most trees a hectare holds (the gap allows 346 at most)
CROWN_M = (3.0, 6.0)  # crown radii
CROWN_AREA_M2 = 78.0  # crown area that sets the density for a tree cover (``tree_density``)
TREE_PIXEL_M = 5.0  # single trees on local maps whose pixels are this fine or finer
TREE_BLOCK_M = 4000.0  # trees are placed and drawn in blocks of this side, to bound memory
CROWN_HASH, TINT_HASH = 16, 17
STAMP_BATCH = 4_000_000  # crown footprint pixels summed at once


def symbol_stream(kind: str) -> Stream:
    return Stream(f"symbols.{kind}", SYMBOL_LEVEL)


def window_places(
    seed: int, centre: tuple[float, float], radius_m: float, pixels: int, planet_m: float
) -> Places:
    """Symbol points of a regional window (azimuthal equidistant, ``pixels`` a side)."""
    lon, lat = centre
    pixel_m = 2 * radius_m / pixels
    middle = inverse_aeqd(np.zeros(1), np.zeros(1), lon, lat, 1.0)[0]

    def places(kind: str, spacing_px: float) -> SymbolPoints:
        budget = 1 / (spacing_px * pixel_m) ** 2
        found = instances(symbol_stream(kind), seed, planet_m, budget, middle, radius_m)
        xy = forward_aeqd(found.xyz, lon, lat, planet_m)
        return SymbolPoints(
            (xy[:, 0] + radius_m) / pixel_m,
            (radius_m - xy[:, 1]) / pixel_m,
            found.rank / (budget * found.area0_m2),
        )

    return places


def world_places(
    seed: int, planet_m: float, shape: tuple[int, int], central_meridian_deg: float
) -> Places:
    """Symbol points of an equirectangular world map of ``shape`` (rows, columns)."""
    rows, columns = shape
    pixel_area = (2 * pi * planet_m / columns) * (pi * planet_m / rows)
    fewest = np.cos(np.radians(WORLD_BUDGET_LATITUDE_DEG))

    def places(kind: str, spacing_px: float) -> SymbolPoints:
        equator = 1 / (spacing_px * spacing_px * pixel_area)
        found = instances(symbol_stream(kind), seed, planet_m, equator / fewest)
        x, y, z = found.xyz.T
        lon = np.degrees(np.arctan2(y, x))
        lat = np.degrees(np.arcsin(np.clip(z, -1, 1)))
        budget = equator / np.maximum(np.cos(np.radians(lat)), fewest)
        return SymbolPoints(
            ((lon - central_meridian_deg + 180) % 360) / 360 * columns,
            (90 - lat) / 180 * rows,
            found.rank / (budget * found.area0_m2),
        )

    return places


@dataclass(frozen=True, slots=True)
class Canopy:
    """Single trees drawn on a window: crown share and crown tint of each pixel."""

    crown: F64  # 0..1 share of the pixel under crowns
    tint: F64  # -0.5..0.5 mean tint of those crowns
    trees: int


def draws_trees(pixel_m: float, finest_level: bool) -> bool:
    return finest_level and pixel_m <= TREE_PIXEL_M


def tree_density(cover: F64) -> F64:
    """Trees per m2 whose crowns cover ``cover`` of the ground (at most TREES_PER_M2).

    Crowns placed at random cover 1 - exp(-density x crown area); the gap between
    trees spreads them, so the area that works here is measured, not the mean crown's.
    """
    open_ground = 1 - np.clip(cover, 0.0, 0.999)
    return np.minimum(-np.log(open_ground) / CROWN_AREA_M2, TREES_PER_M2)


def window_trees(
    seed: int, centre: tuple[float, float], radius_m: float, tree: F64, planet_m: float
) -> Canopy:
    """Single trees of a window whose pixels hold tree cover ``tree`` (pixels, pixels)."""
    pixels = tree.shape[0]
    lon, lat = centre
    pixel_m = 2 * radius_m / pixels
    log_open = np.zeros(pixels * pixels)  # log of the share no crown covers
    tinted = np.zeros(pixels * pixels)
    weight = np.zeros(pixels * pixels)
    blocks = max(1, ceil(2 * radius_m / TREE_BLOCK_M))
    edges = np.linspace(-radius_m, radius_m, blocks + 1)
    shown_total = 0
    low, high = CROWN_M
    for bx in range(blocks):
        for by in range(blocks):
            x0, x1, y0, y1 = edges[bx], edges[bx + 1], edges[by], edges[by + 1]
            if np.hypot(np.clip(0.0, x0, x1), np.clip(0.0, y0, y1)) >= radius_m:
                continue
            middle = inverse_aeqd(
                np.array([(x0 + x1) / 2]), np.array([(y0 + y1) / 2]), lon, lat, planet_m
            )[0]
            # The plane's scale departs from the sphere's by under 1e-4 within 60 km.
            reach = np.hypot(x1 - x0, y1 - y0) / 2 + 1.0
            found = instances(TREES, seed, planet_m, TREES_PER_M2, middle, reach)
            xy = forward_aeqd(found.xyz, lon, lat, planet_m)
            x, y = xy[:, 0], xy[:, 1]
            own = (x >= x0) & (x < x1) & (y >= y0) & (y < y1) & (np.hypot(x, y) < radius_m)
            column, row = (x + radius_m) / pixel_m, (radius_m - y) / pixel_m
            c = np.clip(column.astype(np.int64), 0, pixels - 1)
            r = np.clip(row.astype(np.int64), 0, pixels - 1)
            show = own & found.shows(tree_density(tree[r, c]))
            if not show.any():
                continue
            size = found.hashed(CROWN_HASH)[show]
            radius = (low + (high - low) * size) / pixel_m
            tint = found.hashed(TINT_HASH)[show] - 0.5
            _stamp(column[show], row[show], radius, tint, pixels, log_open, tinted, weight)
            shown_total += int(show.sum())
    crown = 1 - np.exp(log_open)
    tint = np.where(weight > 0, tinted / np.maximum(weight, 1e-12), 0.0)
    return Canopy(crown.reshape(tree.shape), tint.reshape(tree.shape), shown_total)


def _stamp(
    column: F64, row: F64, radius_px: F64, tint: F64, pixels: int,
    log_open: F64, tinted: F64, weight: F64,
) -> None:
    """Anti-aliased crown discs added to the pixel sums (flat arrays, in place).

    Each disc covers its true area: its anti-aliased footprint is scaled to it, so
    crowns smaller than a pixel still shade it by their share.
    """
    reach = ceil(float(radius_px.max()) + 1.0)
    base_c, base_r = np.floor(column).astype(np.int64), np.floor(row).astype(np.int64)
    offsets = [(dx, dy) for dy in range(-reach, reach + 1) for dx in range(-reach, reach + 1)]

    def footprint(dx: int, dy: int) -> F64:
        d = np.hypot(base_c + dx + 0.5 - column, base_r + dy + 0.5 - row)
        return np.clip(radius_px + 0.5 - d, 0.0, 1.0)

    total = np.zeros(len(column))
    for dx, dy in offsets:
        total += footprint(dx, dy)
    scale = np.pi * radius_px * radius_px / np.maximum(total, 1e-12)
    size = pixels * pixels
    held: list[tuple[NDArray[np.int64], F64, F64]] = []
    count = 0

    def add() -> None:
        flat = np.concatenate([part[0] for part in held])
        share = np.concatenate([part[1] for part in held])
        shade = np.concatenate([part[2] for part in held])
        log_open[:] += np.bincount(flat, np.log1p(-share), size)
        tinted[:] += np.bincount(flat, share * shade, size)
        weight[:] += np.bincount(flat, share, size)
        held.clear()

    for dx, dy in offsets:
        share = np.minimum(footprint(dx, dy) * scale, 0.999)
        c, r = base_c + dx, base_r + dy
        ok = (share > 0) & (c >= 0) & (c < pixels) & (r >= 0) & (r < pixels)
        held.append(((r * pixels + c)[ok], share[ok], tint[ok]))
        count += int(ok.sum())
        if count > STAMP_BATCH:
            add()
            count = 0
    if held:
        add()
