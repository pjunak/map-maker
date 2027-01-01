# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false, reportUnknownVariableType=false
# pyright: reportUnknownArgumentType=false
"""Verified planet inputs and local SVG edits for the optional coast step."""

from dataclasses import dataclass
from math import ceil, log10
from pathlib import Path

import numpy as np
import shapely
from PIL import Image, ImageDraw
from scipy.spatial import KDTree
from shapely.affinity import translate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union
from shapely.strtree import STRtree

from map_maker.terrain.adapters.planet_build import FORMER_ICE
from map_maker.terrain.adapters.planet_load import verified_build
from map_maker.terrain.adapters.world_geology import read_geology
from map_maker.terrain.adapters.world_project import read_world_project
from map_maker.terrain.adapters.world_refined_svg import (
    RefinedCoast,
    RefinedShape,
    polygon_parts,
    refined_coast_svg,
)
from map_maker.terrain.adapters.world_wonders import read_wonders
from map_maker.terrain.domain.world import MAX_COAST_DETAIL_KM, WorldFrame, WorldProject
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.pipeline.coast_step import COAST_ALGORITHM, CoastInput, CoastSettings
from map_maker.terrain.pipeline.planet_forcing import source_xy
from map_maker.terrain.pipeline.planet_mesh import B, SphereMesh, mesh_from_triangles
from map_maker.terrain.pipeline.world import prepare_world_map


@dataclass(frozen=True, slots=True)
class CoastSource:
    project: WorldProject
    data: CoastInput
    authored: tuple[tuple[str, BaseGeometry], ...]
    geology: WorldGeologyRecipe | None = None


def read_coast_source(build: Path) -> CoastSource:
    folder, manifest = verified_build(build, ("input.world.json", "planet.npz"))
    optional = tuple(
        name
        for name in (FORMER_ICE, "input.geology.json", "input.wonders.json")
        if name in manifest["outputs"]
    )
    if optional:
        verified_build(folder, optional)
    project = read_world_project(folder / "input.world.json")
    authored: list[tuple[str, BaseGeometry]] = []
    geology = None
    if "input.geology.json" in optional:
        geology, _ = read_geology(folder / "input.geology.json")
        for path in (*geology.ranges, *geology.rivers):
            authored.append((path.name, LineString(path.vertices)))
        for lake in geology.lakes:
            authored.append((lake.name, Polygon(lake.vertices)))
    if "input.wonders.json" in optional:
        wonders, _ = read_wonders(folder / "input.wonders.json")
        for w in wonders.wonders:
            position = Point(w.position) if w.end is None else LineString((w.position, w.end))
            authored.append((w.name, position))
    ice = np.load(folder / FORMER_ICE, allow_pickle=False) if FORMER_ICE in optional else None
    with np.load(folder / "planet.npz", allow_pickle=False) as z:
        mesh = mesh_from_triangles(
            z["xyz"].astype(float), z["triangles"].astype(np.int64), project.frame.radius_km * 1000
        )
        data = CoastInput(
            mesh,
            z["land"].astype(bool),
            z["receiver"].astype(np.int64),
            z["contributing_area_m2"].astype(float),
            z["coast_distance_m"].astype(float) / 1000,
            ice,
            manifest["settings"]["seed"],
            z["volcanic_island"].astype(bool),
        )
    return CoastSource(project, data, tuple(authored), geology)


def _patch(frame: WorldFrame, mesh: SphereMesh, changed: B, target: B, grid: float) -> BaseGeometry:
    """Clip triangles touching a changed node at the new land/sea midpoints.

    Include unchanged neighbours on the same side so a new mouth reaches the sea.
    Work on unit vectors before projecting, then split at the map seam.
    """
    triangles = mesh.triangles[changed[mesh.triangles].any(axis=1)]
    count = target[triangles].sum(axis=1)
    bounds = box(*frame.bounds)
    pieces: list[BaseGeometry] = []
    for n in (1, 2, 3):
        tri = triangles[count == n]
        if not len(tri):
            continue
        # Rotate the unique vertex (land for one, water for two) to the front.
        first = np.argmax(target[tri] == (n == 1), axis=1)
        indices = (first[:, None] + np.arange(3)) % 3
        a, b, c = mesh.xyz[np.take_along_axis(tri, indices, axis=1)].transpose(1, 0, 2)
        corners = (a, a + b, a + c) if n == 1 else (a + b, b, c, a + c) if n == 2 else (a, b, c)
        xyz = np.stack(corners, axis=1)
        xyz /= np.linalg.norm(xyz, axis=2, keepdims=True)
        xy = np.column_stack(source_xy(frame, xyz.reshape(-1, 3))).reshape(len(tri), -1, 2)
        seam = np.ptp(xy[:, :, 0], axis=1) > frame.width / 2
        pieces.append(shapely.union_all(shapely.polygons(xy[~seam])))
        for ring in xy[seam]:
            closed = np.vstack([ring, ring[0]])
            closed[:, 0] = np.unwrap(closed[:, 0], period=frame.width)
            if abs(closed[-1, 0] - closed[0, 0]) > frame.width / 2:
                pole = frame.bounds[1 if ring[:, 1].mean() < np.mean(frame.bounds[1::2]) else 3]
                closed = np.vstack([closed, [closed[-1, 0], pole], [closed[0, 0], pole]])
            part = shapely.make_valid(Polygon(closed))
            for shift in (-frame.width, 0.0, frame.width):
                pieces.append(translate(part, xoff=shift).intersection(bounds))
    # Unwrapping and translating across the seam can leave sub-pixel slivers.
    # Snap the pieces together at the SVG writer's precision.
    return shapely.union_all(pieces, grid_size=grid)


def coast_svg(source: CoastSource, land: B, settings: CoastSettings) -> tuple[str, tuple[str, ...]]:
    """Preserve the drawing away from edits, including shared continent borders."""
    project, data = source.project, source.data
    if np.array_equal(data.land, land):
        return project.source.svg, ()
    drawn = prepare_world_map(project)
    decimals = max(3, ceil(-log10(project.frame.geometry_tolerance)))
    grid = 10.0**-decimals
    removed = _patch(project.frame, data.mesh, data.land & ~land, ~land, grid)
    added = _patch(project.frame, data.mesh, ~data.land & land, land, grid)
    owners = [
        unary_union([Polygon(c.exterior, c.holes) for c in view.components]) for view in drawn.land
    ]
    tree = STRtree(owners)
    additions: dict[int, list[Polygon]] = {}
    shapes: list[RefinedShape] = []
    for island in polygon_parts(added):
        # A detached body is an island even when the nearest owner is mainland.
        near = int(np.min(tree.query_nearest(island)))
        if island.intersects(owners[near]):
            additions.setdefault(near, []).append(island)
        else:
            shapes.append(RefinedShape(island, drawn.land[near].continent_id, "island"))
    for i, (owner, view) in enumerate(zip(owners, drawn.land, strict=True)):
        extended = owner.difference(removed)
        if i in additions:
            extra = unary_union(additions[i])
            others = [owners[j] for j in tree.query(extra) if j != i]
            extended = extended.union(extra.difference(unary_union(others)))
        # Cutting the drawing creates new intersections off the patch grid.
        # Snap the result as geometry so collapsed rings never become SVG paths.
        for p in polygon_parts(shapely.set_precision(extended, grid)):
            shapes.append(RefinedShape(p, view.continent_id, view.role))
    detail = min(data.mesh.spacing_m / 1000, project.coast_detail_km or MAX_COAST_DETAIL_KM)
    coast = RefinedCoast(project, tuple(shapes), float(f"{detail:.8g}"))
    text = refined_coast_svg(coast, data.master_seed, decimals=decimals)
    metadata = (
        f'data-coast-algorithm="{COAST_ALGORITHM}" data-strength="{settings.strength}" '
        f'data-inlets="{int(settings.inlets)}" data-islands="{int(settings.islands)}" '
        f'data-headlands="{int(settings.headlands)}" '
        f'data-ice="{int(settings.ice and data.former_ice is not None)}"'
    )
    conflicts = tuple(name for name, geometry in source.authored if removed.intersects(geometry))
    return text.replace("<svg ", f"<svg {metadata} ", 1), conflicts


def coast_picture(source: CoastSource, land: B) -> Image.Image:
    """Overview with changed samples highlighted even when smaller than one pixel."""
    data = source.data
    frame = source.project.frame
    width, height = 840, 420
    lon, lat = np.meshgrid(
        np.radians((np.arange(width) + 0.5) * 360 / width - 180 + frame.central_meridian_deg),
        np.radians(90 - (np.arange(height) + 0.5) * 180 / height),
    )
    xyz = np.stack((np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)), axis=-1)
    nearest = KDTree(data.mesh.xyz).query(xyz)[1]
    palette = np.array([[34, 62, 86], [219, 211, 179]], np.uint8)
    image = Image.fromarray(palette[land[nearest].astype(np.int8)])
    draw = ImageDraw.Draw(image)
    for mask, color in ((data.land & ~land, "#21ceef"), (land & ~data.land, "#ff8046")):
        x, y = source_xy(frame, data.mesh.xyz[mask])
        col = ((x - frame.bounds[0]) * width / frame.width).astype(int)
        row = ((y - frame.bounds[1]) * height / frame.height).astype(int)
        for u, v in zip(col, row, strict=True):
            draw.ellipse((u - 1, v - 1, u + 1, v + 1), fill=color)
    return image
