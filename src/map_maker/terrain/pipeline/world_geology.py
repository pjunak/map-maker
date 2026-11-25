# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Resolve authored geology into disjoint, spherical-area land and sea coverage."""

from dataclasses import dataclass
from math import fsum, isclose

from shapely.affinity import translate
from shapely.geometry import Point, Polygon, box
from shapely.geometry.base import BaseGeometry
from shapely.ops import unary_union
from shapely.validation import explain_validity

from map_maker.terrain.domain.geometry import LandComponent, Point2D
from map_maker.terrain.domain.sea_floor import MIN_TARGET_WATER_KM2, SeaProfile
from map_maker.terrain.domain.world import WorldFrame
from map_maker.terrain.domain.world_geology import (
    GeologyProfile,
    GeologyProvince,
    WorldGeologyRecipe,
)
from map_maker.terrain.pipeline.control import CancellationToken, check_cancelled
from map_maker.terrain.pipeline.world import (
    WorldMap,
    component_area_km2,
    components_from_geometry,
)


@dataclass(frozen=True, slots=True)
class GeologyRegion:
    id: str
    name: str
    province: bool
    profile: GeologyProfile
    components: tuple[LandComponent, ...]
    area_km2: float
    geometry: BaseGeometry


@dataclass(frozen=True, slots=True)
class GeologyCoverage:
    recipe: WorldGeologyRecipe
    world: WorldMap
    regions: tuple[GeologyRegion, ...]

    def at(self, point: Point2D) -> GeologyRegion | None:
        """Province wins boundary ties; equal-priority shared edges use stable IDs."""
        x0, _, _, _ = self.recipe.world.frame.bounds
        width = self.recipe.world.frame.width
        position = Point(x0 + (point[0] - x0) % width, point[1])
        return next((r for r in self.regions if r.geometry.covers(position)), None)


def province_geometry(province: GeologyProvince, frame: WorldFrame) -> BaseGeometry:
    polygon = Polygon(province.vertices)
    if not polygon.is_valid or polygon.is_empty or polygon.area <= 0:
        raise ValueError(f"{province.name}: invalid polygon ({explain_validity(polygon)}).")
    boundary = box(*frame.bounds)
    return unary_union(
        [
            translate(polygon, xoff=offset).intersection(boundary)
            for offset in (-frame.width, 0.0, frame.width)
        ]
    )


def resolve_geology(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    cancellation: CancellationToken | None = None,
) -> GeologyCoverage:
    """Highest priority replaces the entire default profile, including unknowns."""
    if recipe.world != world.project:
        raise ValueError("Geology recipe belongs to a different world source, frame or ownership.")
    check_cancelled(cancellation)
    continents: dict[str, BaseGeometry] = {}
    for continent in world.continents:
        check_cancelled(cancellation)
        continents[continent.id] = unary_union(
            [
                Polygon(c.exterior, c.holes)
                for land in world.land
                if land.continent_id == continent.id
                for c in land.components
            ]
        )
    remaining = unary_union(list(continents.values()))
    regions: list[GeologyRegion] = []

    def region(
        key: str, name: str, province: bool, profile: GeologyProfile, geometry: BaseGeometry
    ) -> None:
        components = components_from_geometry(geometry)
        area = fsum(component_area_km2(c, recipe.world.frame) for c in components)
        regions.append(GeologyRegion(key, name, province, profile, components, area, geometry))

    for priority in sorted({p.priority for p in recipe.provinces}, reverse=True):
        group: list[tuple[GeologyProvince, BaseGeometry]] = []
        for province in sorted(recipe.provinces, key=lambda p: p.id):
            if province.priority != priority:
                continue
            check_cancelled(cancellation)
            geometry = province_geometry(province, recipe.world.frame).intersection(remaining)
            for other, other_geometry in group:
                if geometry.intersection(other_geometry).area > 0:
                    raise ValueError(
                        f"{province.name} and {other.name} overlap on land at priority {priority}. "
                        "Give one a higher priority or redraw their boundaries."
                    )
            group.append((province, geometry))
            region(province.id, province.name, True, province.profile, geometry)
        remaining = remaining.difference(unary_union([geometry for _, geometry in group]))
    names = {c.id: c.name for c in world.continents}
    for default in sorted(recipe.defaults, key=lambda d: d.continent_id):
        check_cancelled(cancellation)
        region(
            "continent:" + default.continent_id,
            names[default.continent_id],
            False,
            default.profile,
            continents[default.continent_id].intersection(remaining),
        )
    if not isclose(
        fsum(r.area_km2 for r in regions),
        world.land_area_km2,
        rel_tol=1e-9,
        abs_tol=recipe.world.frame.surface_area_km2 * 1e-12,
    ):
        raise ValueError("Resolved geology does not conserve prepared world land area.")
    check_cancelled(cancellation)
    return GeologyCoverage(recipe, world, tuple(regions))


OCEAN_DEFAULT_ID = "ocean"
OCEAN_DEFAULT_NAME = "Ocean default"


@dataclass(frozen=True, slots=True)
class SeaRegion:
    """Water one sea profile governs: a province's sea part or the ocean default."""

    id: str
    name: str
    profile: SeaProfile
    area_km2: float
    geometry: BaseGeometry


def resolve_seas(
    world: WorldMap,
    recipe: WorldGeologyRecipe,
    cancellation: CancellationToken | None = None,
) -> tuple[SeaRegion, ...]:
    """The world's water split among sea parts by priority, the ocean default last.

    Water is the frame minus ``world``'s land. Sea parts of equal priority may not share
    water; each must cover some, and one with a floor target at least
    ``MIN_TARGET_WATER_KM2`` of what it keeps after higher priorities. The ocean
    default takes the rest and has no minimum.
    """
    if recipe.world != world.project:
        raise ValueError("Geology recipe belongs to a different world source, frame or ownership.")
    check_cancelled(cancellation)
    frame = recipe.world.frame
    land = unary_union(
        [Polygon(c.exterior, c.holes) for view in world.land for c in view.components]
    )
    water = box(*frame.bounds).difference(land)

    def area(geometry: BaseGeometry) -> float:
        return fsum(component_area_km2(c, frame) for c in components_from_geometry(geometry))

    remaining = water
    regions: list[SeaRegion] = []
    claiming = [p for p in recipe.provinces if p.sea is not None]
    for priority in sorted({p.priority for p in claiming}, reverse=True):
        group: list[tuple[GeologyProvince, BaseGeometry]] = []
        for province in sorted(claiming, key=lambda p: p.id):
            if province.priority != priority:
                continue
            check_cancelled(cancellation)
            assert province.sea is not None
            geometry = province_geometry(province, frame).intersection(remaining)
            for other, other_geometry in group:
                if geometry.intersection(other_geometry).area > 0:
                    raise ValueError(
                        f"{province.name} and {other.name} overlap at sea at priority "
                        f"{priority}. Give one a higher priority or redraw their boundaries."
                    )
            km2 = area(geometry)
            if km2 <= 0:
                raise ValueError(
                    f"{province.name}: the sea part covers no water; remove it or redraw the "
                    "outline."
                )
            if province.sea.target_m is not None and km2 < MIN_TARGET_WATER_KM2:
                raise ValueError(
                    f"{province.name}: a sea floor target needs at least "
                    f"{MIN_TARGET_WATER_KM2:,.0f} km² of water (this area has {km2:,.0f} km²)."
                )
            group.append((province, geometry))
            regions.append(SeaRegion(province.id, province.name, province.sea, km2, geometry))
        remaining = remaining.difference(unary_union([geometry for _, geometry in group]))
    regions.append(
        SeaRegion(OCEAN_DEFAULT_ID, OCEAN_DEFAULT_NAME, recipe.sea, area(remaining), remaining)
    )
    if not isclose(
        fsum(r.area_km2 for r in regions),
        area(water),
        rel_tol=1e-9,
        abs_tol=frame.surface_area_km2 * 1e-12,
    ):
        raise ValueError("Resolved sea does not conserve the world's water area.")
    check_cancelled(cancellation)
    return tuple(regions)
