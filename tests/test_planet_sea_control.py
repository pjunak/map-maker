# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Authored sea profiles on the planet's sea floor (ADR-0182)."""

from dataclasses import replace
from functools import cache
from pathlib import Path
from typing import Any, cast

import numpy as np
import pytest
from numpy.typing import NDArray
from shapely.geometry import box

from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.domain.sea_floor import SeaProfile, SeaSetting
from map_maker.terrain.domain.world_geology import (
    GeologyProfile,
    GeologyProvince,
    WorldGeologyRecipe,
)
from map_maker.terrain.pipeline.planet import PlanetResult, generate_planet
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_areas import SeaAreas, sea_areas
from map_maker.terrain.pipeline.planet_sea_fabric import fracture_zones
from map_maker.terrain.pipeline.planet_sea_floor import (
    SEA_TARGET_TOLERANCE_M,
    UNRESOLVED,
    SeaTarget,
    authored_ocean_floor,
    ocean_floor,
    plate_sea_floor_age_myr,
)
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, plate_tectonics
from map_maker.terrain.pipeline.world_geology import SeaRegion, resolve_seas

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples/world"
SEED = 3
SEA_SEED = 4
# A small planet, so 20,000 nodes stand about 50 km apart and resolve margins.
RADIUS = 2.0e6
FAST = PlanetSettings(
    nodes=12_000, duration_myr=6.0, step_kyr=250.0, calibration_iterations=1, climate_passes=1
)


class Planet:
    """A north polar continent and the ocean around it, with its plates."""

    def __init__(self, nodes: int) -> None:
        self.mesh: SphereMesh = build_mesh(nodes, RADIUS, 6)
        z = self.mesh.xyz[:, 2]
        self.land: B = z > 0.5
        self.water: B = ~self.land
        self.coast: F64 = coast_distance(self.mesh, self.land)
        self.plates: Tectonics = plate_tectonics(self.mesh, self.land, self.coast, SEED)
        lon = np.degrees(np.arctan2(self.mesh.xyz[:, 1], self.mesh.xyz[:, 0]))
        # Two drawn areas: a strip along the coast and the south polar sea.
        self.strip: B = self.water & (lon > 0) & (lon < 100) & (z > -0.1)
        self.south: B = self.water & (z < -0.5)

    def areas(self, **profiles: SeaProfile) -> SeaAreas:
        """Areas "strip" and "south" (when given) and the ocean default "ocean"."""
        masks = {"strip": self.strip, "south": self.south}
        names = [name for name in ("strip", "south") if name in profiles]
        region = np.where(self.water, len(names), -1)
        for index, name in enumerate(names):
            region[masks[name]] = index
        ocean = profiles.get("ocean", SeaProfile())
        regions = [SeaRegion(name, name, profiles[name], 1e6, box(0, 0, 1, 1)) for name in names]
        regions.append(SeaRegion("ocean", "Ocean default", ocean, 1e7, box(0, 0, 1, 1)))
        return sea_areas(self.mesh, region.astype(np.int64), regions)

    def floor(self, seas: SeaAreas | None = None) -> F64:
        return -ocean_floor(
            self.mesh, self.coast, self.water, SEED, SEA_SEED, None, self.plates, seas
        )

    def report(self, seas: SeaAreas) -> tuple[F64, dict[str, SeaTarget]]:
        floor, targets = authored_ocean_floor(
            self.mesh, self.coast, self.water, SEED, SEA_SEED, None, self.plates, seas
        )
        return -floor, {t.id: t for t in targets}


@cache
def planet(nodes: int = 20_000) -> Planet:
    return Planet(nodes)


def test_all_automatic_profiles_keep_the_procedural_floor_bit_for_bit() -> None:
    world = planet()
    procedural = world.floor()
    for seas in (
        world.areas(),
        world.areas(strip=SeaProfile(), south=SeaProfile()),
    ):
        assert np.array_equal(world.floor(seas), procedural)
        assert world.report(seas)[1] == {}


def test_profiles_never_touch_land_and_keep_water_finite_and_at_least_20_m_deep() -> None:
    world = planet()
    seas = world.areas(
        strip=SeaProfile("shelf-sea", shelf_width_km=0.0),
        south=SeaProfile("deep-basin", 6500.0, relief_m=2000.0),
        ocean=SeaProfile("marginal-basin", 20.0, slope_length_km=10.0),
    )
    depth = world.floor(seas)
    assert np.all(np.isfinite(depth))
    assert np.all(depth[world.land] == 0)
    assert depth[world.water].min() >= 20.0
    assert np.array_equal(world.floor(seas), depth)  # deterministic


def test_weights_sum_to_one_at_sea_and_change_smoothly_across_an_edge() -> None:
    world = planet()
    seas = world.areas(south=SeaProfile("deep-basin", transition_km=800.0))
    total = np.sum([seas.weight(a) for a in range(len(seas.profiles))], axis=0)
    assert np.allclose(total[world.water], 1.0) and np.all(total[world.land] == 0)
    mesh = world.mesh
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    wet = world.water[src] & world.water[mesh.nbr]
    weight = seas.weight(0)
    # Each area blends over its own transition and the weights are normalised, so
    # across this edge the ocean default's narrower 200 km sets the steepest change:
    # a smoothstep rises at most 1.5 / 200 km per metre, and normalising keeps that.
    step = np.abs(weight[src] - weight[mesh.nbr])[wet]
    assert np.all(step <= 2.0 * mesh.length_m[wet] / 200e3)
    assert np.any((weight > 0.1) & (weight < 0.9))
    # Inside the area beyond half the transition it alone governs.
    assert np.any(weight == 1.0) and np.all(weight[~world.south & (weight > 0)] < 0.5)


def test_a_wide_transition_blends_the_floor_where_a_narrow_one_steps() -> None:
    world = planet()
    mesh = world.mesh
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    edge = world.south[src] & world.water[mesh.nbr] & ~world.south[mesh.nbr]

    def jump(transition_km: float) -> float:
        # Both sides of the edge blend over the same width.
        depth = world.floor(world.areas(
            south=SeaProfile("ocean-plateau", 1000.0, relief_m=0.0, transition_km=transition_km),
            ocean=SeaProfile(transition_km=transition_km),
        ))
        return float(np.median(np.abs(depth[src] - depth[mesh.nbr])[edge]))

    assert jump(1000.0) < 0.25 * jump(10.0)


def test_a_floor_target_is_met_on_the_measurement_set() -> None:
    world = planet()
    for profile in (
        SeaProfile("deep-basin"),
        SeaProfile("deep-basin", 6200.0),
        SeaProfile("ocean-plateau"),
        SeaProfile("marginal-basin", 3100.0),
        SeaProfile(floor_depth_m=4000.0),
    ):
        _, report = world.report(world.areas(south=profile))
        row = report["south"]
        assert row.target_m == profile.target_m and row.measure == "normal"
        assert row.measured_m is not None and row.target_m is not None and row.nodes >= 20
        assert abs(row.measured_m - row.target_m) <= SEA_TARGET_TOLERANCE_M
        assert row.within_tolerance is True


def test_two_mesh_sizes_meet_the_same_area_median() -> None:
    medians = []
    for nodes in (12_000, 30_000):
        world = planet(nodes)
        _, report = world.report(world.areas(south=SeaProfile("deep-basin", 4500.0)))
        row = report["south"]
        assert row.measure == "normal" and row.measured_m is not None
        medians.append(row.measured_m)
    assert abs(medians[0] - medians[1]) <= 2 * SEA_TARGET_TOLERANCE_M


def test_each_setting_moves_the_floor_its_way() -> None:
    world = planet()
    procedural = world.floor()
    south, strip = world.south, world.strip

    def floor(**profiles: SeaProfile) -> F64:
        return world.floor(world.areas(**profiles))

    # Plateaus and marginal basins lift the floor, deep basins sink it.
    for profile, sign in (
        (SeaProfile("ocean-plateau"), -1), (SeaProfile("marginal-basin"), -1),
        (SeaProfile("deep-basin", 6500.0), 1),
    ):
        moved = np.median(floor(south=profile)[south]) - np.median(procedural[south])
        assert sign * moved > 300
    # A shelf sea is a flat floor about its target, here and there along the coast.
    seas = world.areas(strip=SeaProfile("shelf-sea"))
    shelf = world.floor(seas)[seas.weight(0) == 1.0]
    assert abs(np.median(shelf) - 80) <= SEA_TARGET_TOLERANCE_M and shelf.max() < 200
    # Keeping less structure narrows the floor about the median.
    flat = SeaProfile("ocean-plateau", 3000.0, relief_m=0.0)
    kept = SeaProfile(floor_depth_m=3000.0, relief_m=0.0)

    def spread(profile: SeaProfile) -> float:
        depth = floor(south=profile)[south]
        return float(np.percentile(depth, 90) - np.percentile(depth, 10))

    assert spread(flat) < 0.5 * spread(kept)
    # Relief is the rms of the fabric (ADR-0189); the long wave adds to both.
    rough = SeaProfile("deep-basin", relief_m=1500.0)
    smooth = SeaProfile("deep-basin", relief_m=0.0)
    assert spread(rough) > spread(smooth) + 400
    # A wide authored shelf keeps the coast shallow; no shelf drops at once.
    near = strip & (world.coast > 100e3) & (world.coast < 200e3)
    wide = floor(strip=SeaProfile(shelf_width_km=400.0))[near]
    none = floor(strip=SeaProfile(shelf_width_km=0.0))[near]
    assert wide.max() <= 140.0 and np.median(none) > 1000
    # A long slope reaches the deep floor later than a short one.
    beyond = strip & (world.coast > 300e3) & (world.coast < 500e3)
    long = floor(strip=SeaProfile(shelf_width_km=50.0, slope_length_km=800.0))[beyond]
    short = floor(strip=SeaProfile(shelf_width_km=50.0, slope_length_km=10.0))[beyond]
    assert np.median(long) < np.median(short) - 500


def test_an_authored_slope_length_moves_the_rises_start(monkeypatch: pytest.MonkeyPatch) -> None:
    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor

    world = planet()
    real = sea_floor.margin_depth
    lengths: list[F64] = []

    def margin_depth(past: F64, shelf: F64 | float, slope: F64, rise: F64, abyss: F64) -> F64:
        lengths.append(np.broadcast_to(slope, past.shape).copy())
        return real(past, shelf, slope, rise, abyss)

    monkeypatch.setattr(sea_floor, "margin_depth", margin_depth)
    seas = world.areas(strip=SeaProfile(slope_length_km=200.0))
    world.floor(seas)
    # The area's own margin takes the authored length (the first margin drawn).
    assert np.allclose(lengths[0][seas.weight(0) == 1.0], 200e3)
    # The rise, the depth the floor gains over a deeper plate floor, starts at that length
    # past the shelf edge and not before: over the area's own margin (a 50 km shelf), a
    # plate floor 2 km deeper changes nothing within 200 km past the edge, and deepens
    # the floor beyond 300 km.
    monkeypatch.setattr(sea_floor, "margin_depth", real)
    seas = world.areas(strip=SeaProfile(shelf_width_km=50.0, slope_length_km=200.0))

    def floor(abyss_m: float) -> F64:
        def plate_floor_depth_m(age: F64) -> F64:
            return np.full_like(age, abyss_m)

        monkeypatch.setattr(sea_floor, "plate_floor_depth_m", plate_floor_depth_m)
        return world.floor(seas)

    at_foot, deeper = floor(sea_floor.SLOPE_FOOT_M), floor(sea_floor.SLOPE_FOOT_M + 2000.0)
    past = world.coast - 50e3
    own = seas.weight(0) == 1.0
    upper = own & (past > 0) & (past < 200e3)
    assert upper.sum() >= 20
    assert np.percentile(np.abs(deeper - at_foot)[upper], 90) < 10
    beyond = own & (past > 300e3)
    assert beyond.sum() >= 20 and np.median((deeper - at_foot)[beyond]) > 300


def test_settings_scale_fracture_zones_and_trenches() -> None:
    world = planet()

    def floor(setting: SeaSetting) -> F64:
        return world.floor(world.areas(ocean=SeaProfile(setting, 3000.0, relief_m=150.0)))

    # Deep and marginal basins differ only in fracture zones (factors 1 and 0): far
    # past the margins their floors differ where the zones lie and nowhere else, but
    # for one offset of the target pass; both keep the same share of structure.
    frame = plate_sea_floor_age_myr(world.mesh, world.water, world.coast, world.plates, SEED)
    assert frame is not None
    zones = fracture_zones(frame, world.mesh.spacing_m)
    far = world.water & (world.coast > 1500e3)
    none, strong = far & (frame.jump == 0), far & (zones > 300.0)
    assert none.sum() > 100 and strong.sum() > 20
    deeper = floor("deep-basin") - floor("marginal-basin")
    deeper -= np.median(deeper[none])
    assert np.all(np.abs(deeper[none]) < 1e-6)
    assert np.abs(deeper[strong]).max() > 100.0
    # A plateau keeps no trench (factor 0); a marginal basin keeps them. Their other
    # difference, the structure kept (0.1 against 0.3), is far smaller than a trench.
    lifted = floor("marginal-basin") - floor("ocean-plateau")
    assert np.max(lifted[world.water] - np.median(lifted[world.water])) > 1500


def test_coarse_areas_fall_back_or_are_not_resolved() -> None:
    world = planet()
    mesh = world.mesh
    lon = np.degrees(np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0]))
    lat = np.degrees(np.arcsin(mesh.xyz[:, 2]))
    for half_width, measure in ((1.0, UNRESOLVED), (3.0, "fallback")):
        small = world.water & (np.abs(lon - 120) < half_width) & (np.abs(lat + 30) < half_width)
        region = np.where(world.water, 1, -1)
        region[small] = 0
        regions = [
            SeaRegion("small", "Small", SeaProfile("ocean-plateau"), 2e4, box(0, 0, 1, 1)),
            SeaRegion("ocean", "Ocean default", SeaProfile(), 1e7, box(0, 0, 1, 1)),
        ]
        seas = sea_areas(mesh, region.astype(np.int64), regions)
        floor, report = world.report(seas)
        row = report["small"]
        assert row.measure == measure, (half_width, row)
        assert np.all(np.isfinite(floor)) and floor[world.water].min() >= 20
        if measure == UNRESOLVED:
            assert row.measured_m is None and row.within_tolerance is None
        else:
            assert row.measured_m is not None and 5 <= row.nodes < 20


# Sea parts against the world


def _province(
    name: str, box_xy: tuple[float, float, float, float], sea: SeaProfile | None, priority: int = 0
) -> GeologyProvince:
    x0, y0, x1, y1 = box_xy
    return GeologyProvince(
        f"province-{name.lower().replace(' ', '-')}", name,
        ((x0, y0), (x1, y0), (x1, y1), (x0, y1)), priority, GeologyProfile(), sea,
    )


def _recipe(*provinces: GeologyProvince, sea: SeaProfile | None = None) -> WorldGeologyRecipe:
    from geology_structures import example_recipe

    recipe = example_recipe()
    return replace(
        recipe, provinces=(*recipe.provinces, *provinces), sea=sea or recipe.sea
    )


SHELF = _province("Eastern Shelf", (285.0, 55.0, 340.0, 110.0), SeaProfile("shelf-sea"), 30)
BASIN = _province("Southern Deep", (60.0, 135.0, 180.0, 165.0), SeaProfile("deep-basin"), 30)


def test_sea_parts_resolve_by_priority_and_conserve_the_water() -> None:
    world = open_world(EXAMPLES / "four-shores.world.json")
    under = _province("Under", (300.0, 60.0, 320.0, 80.0), SeaProfile("deep-basin"), 5)
    regions = resolve_seas(world, _recipe(SHELF, BASIN, replace(under, vertices=(
        (300.0, 60.0), (350.0, 60.0), (350.0, 80.0), (300.0, 80.0)))))
    assert [r.id for r in regions] == [
        "province-eastern-shelf", "province-southern-deep", "province-under", "ocean"
    ]
    # The lower-priority part keeps only the water east of the shelf.
    assert regions[2].area_km2 < 0.5 * regions[0].area_km2
    water = world.project.frame.surface_area_km2 - world.land_area_km2
    assert sum(r.area_km2 for r in regions) == pytest.approx(water, rel=1e-6)


@pytest.mark.parametrize(
    ("provinces", "message"),
    [
        (
            (_province("Inland", (200.0, 70.0, 230.0, 100.0), SeaProfile()),),
            "Inland: the sea part covers no water; remove it or redraw the outline.",
        ),
        (
            (SHELF, _province("Hidden", (300.0, 60.0, 320.0, 80.0), SeaProfile(), 10)),
            "Hidden: the sea part covers no water; remove it or redraw the outline.",
        ),
        (
            (_province("Puddle", (300.0, 25.0, 301.0, 26.0), SeaProfile("shelf-sea")),),
            "Puddle: a sea floor target needs at least 10,000 km² of water (this area has",
        ),
        (
            (SHELF, _province("Rival", (330.0, 100.0, 350.0, 120.0), SeaProfile(), 30)),
            "Rival and Eastern Shelf overlap at sea at priority 30. Give one a higher "
            "priority or redraw their boundaries.",
        ),
    ],
)
def test_sea_parts_that_do_not_fit_the_water_are_refused(
    provinces: tuple[GeologyProvince, ...], message: str
) -> None:
    world = open_world(EXAMPLES / "four-shores.world.json")
    with pytest.raises(ValueError, match="^" + message.replace("(", r"\(")):
        resolve_seas(world, _recipe(*provinces))


def test_a_planet_refuses_a_sea_part_before_any_work(monkeypatch: pytest.MonkeyPatch) -> None:
    world = open_world(EXAMPLES / "four-shores.world.json")

    def no_work(*_args: object, **_kwargs: object) -> None:
        raise AssertionError("the build started")

    monkeypatch.setattr("map_maker.terrain.pipeline.planet_ground.build_mesh", no_work)
    puddle = _province("Puddle", (300.0, 25.0, 301.0, 26.0), SeaProfile("shelf-sea"))
    with pytest.raises(ValueError, match="Puddle: a sea floor target needs"):
        generate_planet(world, FAST, _recipe(puddle))


@cache
def _built(kind: str) -> PlanetResult:
    world = open_world(EXAMPLES / "four-shores.world.json")
    recipe = {
        "example": _recipe(),
        "automatic part": _recipe(replace(SHELF, sea=SeaProfile())),
        "authored": _recipe(SHELF, BASIN),
    }[kind]
    return generate_planet(world, FAST, recipe)


def test_an_authored_planet_keeps_its_land_and_reports_each_target() -> None:
    example, authored = _built("example"), _built("authored")
    assert "sea_regions" not in example.metrics
    assert np.array_equal(authored.land, example.land)
    assert np.array_equal(authored.elevation_m[authored.land], example.elevation_m[example.land])
    sea = ~authored.land
    assert np.all(np.isfinite(authored.elevation_m))
    assert not np.array_equal(authored.elevation_m[sea], example.elevation_m[sea])
    rows = {row["id"]: row for row in cast(list[dict[str, Any]], authored.metrics["sea_regions"])}
    assert set(rows) == {"province-eastern-shelf", "province-southern-deep"}
    for key, target in (("province-eastern-shelf", 80.0), ("province-southern-deep", 5000.0)):
        row = rows[key]
        assert row["target_m"] == target and row["setting"] in ("shelf-sea", "deep-basin")
        assert row["measure"] in ("normal", "fallback") and row["nodes"] >= 5
        assert row["area_km2"] > 1e6
        if row["measure"] == "normal":
            assert row["within_tolerance"] is True
    # An automatic sea part changes nothing.
    automatic = _built("automatic part")
    assert np.array_equal(automatic.elevation_m, example.elevation_m)
    assert "sea_regions" not in automatic.metrics
