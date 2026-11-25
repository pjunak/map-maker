# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Drawn lakes on the planet (ADR-0184).

A lake drawn in the geology recipe is an outline and an "always full" flag; its depth
and level are not authored. It is checked against the world before any heavy work
(``resolve_lakes``), then placed on every mesh a build erodes (``place_lakes``).
During erosion the outline gets no uplift, fading to the surrounding uplift over one
mesh spacing outside it (``PlacedLakes.uplift_keep``). On the final ground its bed is
cut ``LAKE_BED_M`` below its lowest rim (``cut_beds``), and ``balance_lakes`` fills it
by its climate, or holds it full when it is always full. A final mesh with fewer than
``MIN_LAKE_NODES`` nodes inside the outline skips the lake and the build reports the
size that would hold it (``lake_report``); nothing is refused for size.
"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
import shapely
from numpy.typing import NDArray
from scipy.spatial import KDTree
from shapely.affinity import translate
from shapely.geometry import LinearRing, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union

from map_maker.terrain.domain.planet import MAX_PLANET_NODES
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import WorldGeologyRecipe
from map_maker.terrain.domain.world_structures import DrawnLake
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.planet_forcing import node_source_xy
from map_maker.terrain.pipeline.planet_lakes import Lakes
from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.world import (
    WorldMap,
    component_area_km2,
    components_from_geometry,
)

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

# The bed is cut this far below the lowest rim at its deepest, as a paraboloid from
# the outline inwards; regional maps draw a lake as water at its level, so its depth
# barely shows (design 2026-11-24, version 2).
LAKE_BED_M = 100.0
LAKE_EDGE_M = 0.5  # the bed's nodes nearest the outline lie this far below the rim
# A lake needs this many nodes of the final mesh inside its outline: one node is
# 7.7 % of a 13-node outline, so fewer would make its water a sampling accident.
MIN_LAKE_NODES = 8
# A lake the climate fills over less than this share of its outline is reported as
# mostly dry.
DRY_SHARE = 0.5
# A lake whose water outside its outline covers more than this share of the outline's
# area floods past it and is not honoured. Water on the rim nodes is the mesh's
# sampling of the outline (one rim node is an eighth of a lake of MIN_LAKE_NODES
# nodes); water beyond them is printed whatever its area.
OUTSIDE_SHARE = 0.25
OUTLINE_STEP_M = 2e3  # outlines are sampled this often to measure distances to them


@dataclass(frozen=True, slots=True)
class LakeShape:
    """A drawn lake checked against the world."""

    id: str
    name: str
    always_full: bool
    geometry: BaseGeometry  # in the source frame, cut at the frame's edges
    outline: F64  # (n, 3) unit vectors along the outline, OUTLINE_STEP_M apart
    area_km2: float

    def needs_nodes(self, radius_m: float) -> int:
        """The smallest build size expected to put ``MIN_LAKE_NODES`` nodes inside."""
        sphere_km2 = 4 * math.pi * (radius_m / 1e3) ** 2
        return rounded_up(math.ceil(MIN_LAKE_NODES * sphere_km2 / max(self.area_km2, 1e-9)))


def rounded_up(nodes: int) -> int:
    """``nodes`` rounded up to two significant figures."""
    scale = 10 ** max(len(str(nodes)) - 2, 0)
    return -(-nodes // scale) * scale


def _units(frame: WorldFrame, xy: F64) -> F64:
    x0, y0 = frame.bounds[0], frame.bounds[1]
    lon = np.radians(frame.central_meridian_deg + (xy[:, 0] - x0) / frame.width * 360 - 180)
    lat = np.radians(90 - (xy[:, 1] - y0) / frame.height * 180)
    return np.stack([np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1)


def _refusal(lake: DrawnLake) -> str:
    return f"{lake.name}: a lake must lie on land and be a simple outline."


def lake_geometry(lake: DrawnLake, frame: WorldFrame) -> BaseGeometry:
    """A lake outline in the frame, with its copies across the longitude seam.

    Refuses, naming the lake, an outline that crosses or touches itself.
    """
    polygon = Polygon(lake.vertices)
    if not LinearRing(lake.vertices).is_simple or not polygon.is_valid or polygon.area <= 0:
        raise ValueError(_refusal(lake))
    edge = box(*frame.bounds)
    return unary_union([
        translate(polygon, xoff=offset).intersection(edge)
        for offset in (-frame.width, 0.0, frame.width)
    ])


def resolve_lakes(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    cancellation: CancellationToken | None = None,
) -> tuple[LakeShape, ...]:
    """The recipe's lakes checked against ``world``, in recipe order.

    Refuses, with a message naming the lake, an outline that crosses itself or does
    not lie wholly on land, and two lakes that overlap.
    """
    if recipe.world != world.project:
        raise ValueError("Geology recipe belongs to a different world source, frame or ownership.")
    frame = world.project.frame
    radius_m = frame.radius_km * 1000
    land = unary_union(
        [Polygon(c.exterior, c.holes) for view in world.land for c in view.components]
    )
    shapely.prepare(land)
    step = min(frame.width / (2 * math.pi * radius_m), frame.height / (math.pi * radius_m))
    shapes: list[LakeShape] = []
    for lake in recipe.lakes:
        check_cancelled(cancellation)
        geometry = lake_geometry(lake, frame)
        if not land.covers(geometry):
            raise ValueError(_refusal(lake))
        for other in shapes:
            if geometry.intersection(other.geometry).area > 0:
                raise ValueError(f"{other.name} and {lake.name} overlap; lakes may not overlap.")
        outline = shapely.get_coordinates(
            shapely.segmentize(LinearRing(lake.vertices), step * OUTLINE_STEP_M)
        )
        area = math.fsum(component_area_km2(c, frame) for c in components_from_geometry(geometry))
        shapes.append(LakeShape(
            lake.id, lake.name, lake.always_full, geometry, _units(frame, outline), area,
        ))
    return tuple(shapes)


@dataclass(frozen=True, slots=True)
class PlacedLakes:
    """Drawn lakes on one mesh.

    ``lake`` gives each node the index of the lake whose outline holds it, among the
    lakes this mesh holds (-1 elsewhere); ``inside`` counts each lake's land nodes
    whether held or not. ``depth`` is each lake node's distance (m) inside its
    outline, for the bed. ``uplift_keep`` (0..1) scales uplift, None where no lake
    changes it.
    """

    shapes: tuple[LakeShape, ...]
    nodes: int
    lake: I64
    inside: tuple[int, ...]
    held: tuple[bool, ...]
    depth_m: F64
    uplift_keep: F64 | None

    @property
    def mask(self) -> B:
        """The nodes of every lake this mesh holds."""
        return self.lake >= 0

    def needs(self, k: int, radius_m: float) -> int:
        return self.shapes[k].needs_nodes(radius_m)


def place_lakes(
    shapes: Sequence[LakeShape],
    mesh: SphereMesh,
    land: B,
    frame: WorldFrame,
    built: Sequence[bool] | None = None,
) -> PlacedLakes:
    """``shapes`` on ``mesh``: which nodes each outline holds, and its uplift fade.

    On the final mesh (``built`` None) a lake with fewer than ``MIN_LAKE_NODES``
    nodes inside is skipped: it changes nothing. On a coarser mesh ``built`` says
    which lakes the final mesh holds: each of those fades uplift whatever its nodes
    there, and the mesh holds as lakes those with ``MIN_LAKE_NODES`` nodes of its
    own; the others change nothing.
    """
    x, y = node_source_xy(frame, mesh)
    lake = np.full(mesh.size, -1, dtype=np.int64)
    depth = np.zeros(mesh.size)
    keep = np.ones(mesh.size)
    counts: list[int] = []
    held: list[bool] = []
    reach = 2 * math.sin(mesh.spacing_m / mesh.radius_m / 2)  # one spacing, as a chord
    faded = False
    for k, shape in enumerate(shapes):
        shapely.prepare(shape.geometry)
        inside = land & np.asarray(shapely.contains_xy(shape.geometry, x, y), dtype=bool)
        count = int(inside.sum())
        counts.append(count)
        enough = count >= MIN_LAKE_NODES
        active = enough if built is None else built[k]
        held.append(enough and active)
        if not active:
            continue
        tree = KDTree(shape.outline)
        nodes = np.flatnonzero(inside)
        if enough:
            lake[nodes] = k
            chord = np.asarray(tree.query(mesh.xyz[nodes])[0], dtype=np.float64)
            depth[nodes] = 2 * mesh.radius_m * np.arcsin(np.minimum(chord / 2, 1.0))
        # No uplift inside, fading to the surrounding uplift over one spacing outside;
        # measured from the outline, so a mesh with no node inside lowers the ground too.
        chord, _ = tree.query(mesh.xyz, distance_upper_bound=reach)
        near = np.flatnonzero(np.isfinite(np.asarray(chord, dtype=np.float64)) & ~inside)
        distance = 2 * mesh.radius_m * np.arcsin(
            np.minimum(np.asarray(chord, dtype=np.float64)[near] / 2, 1.0)
        )
        t = np.clip(distance / mesh.spacing_m, 0.0, 1.0)
        keep[near] = np.minimum(keep[near], t * t * (3 - 2 * t))
        keep[inside] = 0.0
        faded = True
    return PlacedLakes(
        tuple(shapes), mesh.size, lake, tuple(counts), tuple(held), depth,
        keep if faded else None,
    )


@dataclass(frozen=True, slots=True)
class LakeOutlet:
    """The course the planet picked for a drawn lake that a drawn river ends in and
    none leaves (ADR-0184, second revision).

    ``river`` is the drawn river carried on through the lake by it; ``joins`` names
    the drawn river it ends on (id, name), None for the sea; ``mouth`` is where it
    reaches that, None when no route keeps clear of the lake's rivers and other lakes.
    ``held``: the final mesh holds the carried river, and so the outlet.
    """

    lake: int
    river: str
    joins: tuple[str, str] | None
    mouth: F64 | None
    length_m: float
    held: bool = True


def rims(mesh: SphereMesh, nodes: B) -> B:
    """The nodes beside ``nodes``, not among them."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    out = np.zeros(mesh.size, dtype=bool)
    out[mesh.nbr[nodes[src]]] = True
    return out & ~nodes


def lowest_rims(mesh: SphereMesh, placed: PlacedLakes, ground_m: F64, land: B) -> F64:
    """Each held lake's lowest land rim on ``ground_m``; NaN for lakes not held."""
    levels = np.full(len(placed.shapes), np.nan)
    for k in range(len(placed.shapes)):
        nodes = placed.lake == k
        rim = rims(mesh, nodes) & land
        if nodes.any() and rim.any():
            levels[k] = float(ground_m[rim].min())
    return levels


def cut_beds(
    placed: PlacedLakes, ground_m: F64, levels: F64, floor_m: float
) -> F64:
    """``ground_m`` with each held lake's bed cut below its level in ``levels``.

    The bed is a paraboloid from ``LAKE_EDGE_M`` below the level at the outline to
    ``LAKE_BED_M`` below it at the node deepest inside; it only lowers, never below
    ``floor_m``. Lakes whose level is NaN are left alone.
    """
    out = ground_m.copy()
    for k in range(len(placed.shapes)):
        nodes = placed.lake == k
        level = float(levels[k])
        if not nodes.any() or not np.isfinite(level):
            continue
        b = placed.depth_m[nodes]
        share = 1 - (1 - b / max(float(b.max()), 1e-9)) ** 2
        bed = level - LAKE_EDGE_M - (LAKE_BED_M - LAKE_EDGE_M) * share
        out[nodes] = np.maximum(np.minimum(ground_m[nodes], bed), floor_m)
    return out


def lake_report(
    placed: PlacedLakes,
    mesh: SphereMesh,
    lakes: Lakes,
    rim_m: F64,
    floor_m: float,
    outlets: Sequence[LakeOutlet] = (),
) -> list[dict[str, object]]:
    """What each drawn lake became on the finished planet.

    Whether this build holds it (else the size that would), and for a held lake the
    lowest rim its bed was cut below (``rim_m``), the level, area and closure of the lake
    water over its outline, the share of the outline under water, water standing
    outside the outline and the open lake's outflow. A lake is ``honoured`` when held,
    under water over at least ``DRY_SHARE`` of its outline and with no more than
    ``OUTSIDE_SHARE`` of the outline's area in water outside it; otherwise
    ``not_honoured_because`` says why. A lake whose lowest rim lies less than
    ``LAKE_EDGE_M`` above the land floor ``floor_m`` has no bed to hold water.
    A lake with one of ``outlets`` says where the course the planet picked for it
    reaches the sea or the river it joins, or that no route was found.
    """
    entries: list[dict[str, object]] = []
    area_km2 = mesh.area_m2 / 1e6
    picked = {o.lake: o for o in outlets}
    for k, shape in enumerate(placed.shapes):
        outlet = picked.get(k)
        entry: dict[str, object] = {
            "id": shape.id, "name": shape.name, "always_full": shape.always_full,
            "built": placed.held[k], "nodes_inside": placed.inside[k],
            "needs_nodes": None, "outline_km2": round(shape.area_km2, 1),
            "level_m": None, "rim_m": None, "area_km2": None, "filled_share": None,
            "outside_km2": None, "endorheic": None, "outflow_m3_s": None,
            "outlet": None if outlet is None else _outlet_entry(outlet),
        }
        drains = "" if outlet is None else _outlet_clause(outlet)
        why: str | None = None
        if not placed.held[k]:
            needs = shape.needs_nodes(mesh.radius_m)
            entry["needs_nodes"] = needs
            size = (
                f"it needs {node_words(needs)} nodes" if needs <= MAX_PLANET_NODES
                else f"no build size holds it ({node_words(MAX_PLANET_NODES)} nodes at most)"
            )
            why = (
                f"it is skipped at this size: its outline holds {placed.inside[k]} nodes of "
                f"this mesh, fewer than {MIN_LAKE_NODES}; {size}"
            )
            message = (
                f"{shape.name} is skipped at this size ({shape.area_km2:,.0f} km²): no basin, "
                f"no water; {size}."
            )
        else:
            nodes = placed.lake == k
            ids = lakes.lake[nodes]
            wet = ids >= 0
            share = float(np.mean(wet))
            entry["filled_share"] = round(share, 3)
            rim = float(rim_m[k])
            entry["rim_m"] = round(rim, 1)
            kind = "always full" if shape.always_full else "filled by its climate"
            outside = 0.0
            if not wet.any():
                message = f"{shape.name}: built at this size ({kind}); it holds no water{drains}."
            else:
                main = int(np.bincount(ids[wet]).argmax())
                water = lakes.lake == main
                level = float(lakes.level_m[main])
                closed = bool(lakes.endorheic[main])
                outside = float(area_km2[water & ~nodes].sum())
                entry.update(
                    level_m=round(level, 1),
                    area_km2=round(float(lakes.area_m2[main]) / 1e6, 1),
                    outside_km2=round(outside, 1),
                    endorheic=closed,
                )
                outflow = None if closed else float(lakes.discharge_m3_s[water].max())
                entry["outflow_m3_s"] = None if outflow is None else round(outflow, 2)
                flows = (
                    "closed: its water never reaches the sea" if closed
                    else f"open, flowing out at {outflow:,.0f} m³/s"
                )
                beyond = (water & ~nodes & ~rims(mesh, nodes)).any()
                message = (
                    f"{shape.name}: built at this size ({kind}); level {level:,.0f} m, "
                    f"{float(lakes.area_m2[main]) / 1e6:,.0f} km² of water covering "
                    f"{share:.0%} of its outline"
                    + (f", {outside:,.0f} km² of it outside the outline" if beyond else "")
                    + f"; {flows}{drains}."
                )
            if share < DRY_SHARE:
                if rim - LAKE_EDGE_M < floor_m:
                    advice = (
                        f"; its lowest rim stands at {rim:,.1f} m, at the land floor (land "
                        f"stays {floor_m:g} m above sea level), so it has no bed to hold "
                        "water: draw it on higher ground, higher up its river or off it"
                    )
                elif shape.always_full:
                    advice = ""
                else:
                    advice = (
                        "; the climate does not fill it: mark it always full (fantastic) or "
                        "draw it where more water reaches it"
                    )
                why = f"water covers only {share:.0%} of its outline{advice}"
            elif outside > OUTSIDE_SHARE * shape.area_km2:
                why = (
                    f"{outside:,.0f} km² of its water stands outside its outline, "
                    f"{outside / shape.area_km2:.0%} of the outline's area: its basin fills "
                    "above its rim; draw it where its river runs on through it, or off "
                    "the river"
                )
        entry["honoured"] = why is None
        entry["not_honoured_because"] = why
        entry["message"] = message
        entries.append(entry)
    return entries


def _lonlat(xyz: F64) -> list[float]:
    return [
        round(float(np.degrees(np.arctan2(xyz[1], xyz[0]))), 3),
        round(float(np.degrees(np.arcsin(np.clip(xyz[2], -1, 1)))), 3),
    ]


def _outlet_entry(outlet: LakeOutlet) -> dict[str, object]:
    """The report's ``outlet`` field: the course the planet picked for the lake."""
    return {
        "picked_by_planet": True,
        "river": outlet.river,
        "held": outlet.held,
        "found": outlet.mouth is not None,
        "reaches": None if outlet.mouth is None else "sea" if outlet.joins is None
        else outlet.joins[0],
        "mouth_lonlat": None if outlet.mouth is None else _lonlat(outlet.mouth),
        "length_km": None if outlet.mouth is None else round(outlet.length_m / 1e3, 1),
    }


def _outlet_clause(outlet: LakeOutlet) -> str:
    """The lake line's clause on the course the planet picked for it."""
    if outlet.mouth is None:
        return (
            f"; no course from it to the sea keeps clear of {outlet.river} and other drawn "
            "lakes, so it has no outlet"
        )
    if not outlet.held:
        return f"; its outlet is not held at this size, as {outlet.river} is not"
    lon, lat = _lonlat(outlet.mouth)
    where = "the sea" if outlet.joins is None else outlet.joins[1]
    return (
        f"; the planet picked its outlet: a {outlet.length_m / 1e3:,.0f} km course to "
        f"{where} near {lat:.1f}°, {lon:.1f}°"
    )


def node_words(nodes: int) -> str:
    if nodes >= 1_000_000:
        return f"{nodes / 1e6:.1f} million"
    return f"{nodes:,}"
