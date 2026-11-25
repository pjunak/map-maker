"""Authored geological hypotheses, independent of any terrain simulation.

A recipe (ADR-0181) holds continent defaults and priority provinces, the ocean's
default sea profile and sea profiles of provinces, and drawn ranges, river courses
and lakes.
"""

from dataclasses import dataclass, field
from re import fullmatch
from typing import Literal

from map_maker.terrain.domain.geometry import Point2D
from map_maker.terrain.domain.landforms import LandformSettings
from map_maker.terrain.domain.sea_floor import SeaProfile
from map_maker.terrain.domain.world import WorldProject
from map_maker.terrain.domain.world_structures import (
    DrawnLake,
    DrawnRange,
    DrawnRiver,
    check_placement,
    check_structures,
    finite_number,
    require_name,
)

type GeologicalSetting = Literal[
    "unspecified", "stable-interior", "active-belt", "rift", "volcanic", "sedimentary-basin"
]
GEOLOGICAL_SETTINGS: tuple[GeologicalSetting, ...] = (
    "unspecified",
    "stable-interior",
    "active-belt",
    "rift",
    "volcanic",
    "sedimentary-basin",
)
# Names and one-line meanings shown in the app; ``pipeline.planet_forcing`` owns
# the heights and erodibility each setting asks for.
SETTING_TEXT: dict[GeologicalSetting, tuple[str, str]] = {
    "unspecified": (
        "Automatic", "No preference: ranges are placed as they would be without geology."
    ),
    "stable-interior": (
        "Stable interior", "An old, quiet continental core: low plains and broad plateaus."
    ),
    "active-belt": (
        "Active mountain belt", "Young ranges still rising, like the Andes or the Himalaya."
    ),
    "rift": ("Rift", "Land pulling apart: hills, fault scarps and deep lake basins."),
    "volcanic": ("Volcanic", "Volcanic highlands crowned by large cones."),
    "sedimentary-basin": (
        "Sedimentary basin", "Sinking lowland filled with soft sediment: flat, easily eroded."
    ),
}
MAX_PROVINCES = 128
MAX_PROVINCE_VERTICES = 256
MAX_AGE_MA = 1_000_000.0
# What a recipe may hold that the planet cannot build yet. The package that builds a
# kind removes its line here in the same commit.
NOT_BUILT_YET: frozenset[str] = frozenset({
    "sea floors",
    "ranges",
    "rivers",
    "lakes",
})


@dataclass(frozen=True, slots=True)
class GeologyProfile:
    """Blank ages are unknown; duration is not an age or a different present."""

    setting: GeologicalSetting = "unspecified"
    crust_age_ma: float | None = None
    rejuvenation_age_ma: float | None = None
    evolution_duration_ma: float | None = None
    landform: LandformSettings | None = None

    def __post_init__(self) -> None:
        if self.setting not in GEOLOGICAL_SETTINGS:
            raise ValueError("Unknown geological setting.")
        for label, value in (
            ("Crust age", self.crust_age_ma),
            ("Rejuvenation age", self.rejuvenation_age_ma),
            ("Simulation duration", self.evolution_duration_ma),
        ):
            if value is not None and (not finite_number(value) or not 0 <= value <= MAX_AGE_MA):
                raise ValueError(f"{label} must be blank or 0-{MAX_AGE_MA:g} Ma.")


@dataclass(frozen=True, slots=True)
class ContinentGeology:
    continent_id: str
    profile: GeologyProfile = GeologyProfile()


@dataclass(frozen=True, slots=True)
class GeologyProvince:
    """Source-linear polygon; unwrapped x coordinates permit a seam crossing.

    ``sea`` is the province's sea part, which claims its water; ``None`` claims none.
    """

    id: str
    name: str
    vertices: tuple[Point2D, ...]
    priority: int = 0
    profile: GeologyProfile = GeologyProfile()
    sea: SeaProfile | None = None

    def __post_init__(self) -> None:
        require_name(self.id, "Province ID")
        if not fullmatch(r"province-[A-Za-z0-9][A-Za-z0-9_-]*", self.id):
            raise ValueError(
                "Province ID must start with province- and use letters, digits, _ or -."
            )
        require_name(self.name, "Province name")
        if type(self.priority) is not int or not 0 <= self.priority <= 100:
            raise ValueError("Province priority must be an integer from 0 to 100.")
        if not 3 <= len(self.vertices) <= MAX_PROVINCE_VERTICES:
            raise ValueError(f"A province needs 3-{MAX_PROVINCE_VERTICES} vertices.")
        if any(len(p) != 2 or any(not finite_number(v) for v in p) for p in self.vertices):
            raise ValueError("Province vertices must be finite coordinate pairs.")
        if len(set(self.vertices)) != len(self.vertices):
            raise ValueError("Province vertices must be distinct; do not repeat the closing point.")


@dataclass(frozen=True, slots=True)
class WorldGeologyRecipe:
    """``sea`` is the ocean default: the sea profile of all water no province claims."""

    world: WorldProject
    defaults: tuple[ContinentGeology, ...]
    provinces: tuple[GeologyProvince, ...] = ()
    sea: SeaProfile = field(default_factory=SeaProfile)
    ranges: tuple[DrawnRange, ...] = ()
    rivers: tuple[DrawnRiver, ...] = ()
    lakes: tuple[DrawnLake, ...] = ()

    def __post_init__(self) -> None:
        owners = {c.id for c in self.world.continents}
        if len(self.defaults) != len(owners) or {d.continent_id for d in self.defaults} != owners:
            raise ValueError("Geology needs exactly one default for each retained continent.")
        if len(self.provinces) > MAX_PROVINCES:
            raise ValueError(f"A recipe supports at most {MAX_PROVINCES} provinces.")
        if len({p.id for p in self.provinces}) != len(self.provinces):
            raise ValueError("Province IDs must be unique.")
        if len({p.name.casefold() for p in self.provinces}) != len(self.provinces):
            raise ValueError("Province names must be unique.")
        for province in self.provinces:
            check_placement(province.name, province.vertices, self.world.frame, closed=True)
        check_structures(self.ranges, self.rivers, self.lakes, self.world.frame)


def blank_geology(world: WorldProject) -> WorldGeologyRecipe:
    return WorldGeologyRecipe(world, tuple(ContinentGeology(c.id) for c in world.continents))


def follow_world(recipe: WorldGeologyRecipe, world: WorldProject) -> WorldGeologyRecipe:
    """The recipe for an edited version of its world, drawn from the same source map.

    Renaming, rescaling or reassigning shapes keeps the geology: continent defaults
    follow their continents, new continents start unspecified and removed ones drop
    out. Provinces, seas and drawn structures stay where they were drawn on the
    source map, so they must still fit the edited frame.
    """
    if world.source.sha256 != recipe.world.source.sha256:
        raise ValueError("This geology was drawn on another source map; it cannot follow it.")
    profiles = {d.continent_id: d.profile for d in recipe.defaults}
    return WorldGeologyRecipe(
        world,
        tuple(ContinentGeology(c.id, profiles.get(c.id, GeologyProfile()))
              for c in world.continents),
        recipe.provinces,
        recipe.sea,
        recipe.ranges,
        recipe.rivers,
        recipe.lakes,
    )


def unbuilt_parts(recipe: WorldGeologyRecipe) -> tuple[str, ...]:
    """What the recipe holds that the planet cannot build yet, with counts."""
    seas = (recipe.sea, *(p.sea for p in recipe.provinces if p.sea is not None))
    counts = (
        ("sea floors", "authored sea floors", sum(not s.automatic for s in seas)),
        ("ranges", "drawn ranges", len(recipe.ranges)),
        ("rivers", "drawn rivers", len(recipe.rivers)),
        ("lakes", "drawn lakes", len(recipe.lakes)),
    )
    return tuple(
        f"{label} ({count})" for kind, label, count in counts if kind in NOT_BUILT_YET and count
    )


def refuse_unbuilt(recipe: WorldGeologyRecipe | None) -> None:
    """Refuse, before any work, a recipe holding what the planet cannot build yet."""
    parts = () if recipe is None else unbuilt_parts(recipe)
    if parts:
        listed = parts[0] if len(parts) == 1 else f"{', '.join(parts[:-1])} or {parts[-1]}"
        raise ValueError(
            f"This version cannot yet build {listed}. Remove them from the geology recipe, "
            "or build with a version that supports them."
        )
