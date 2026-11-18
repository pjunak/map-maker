"""Land cover as a function of world position (ADR-0168)."""

import numpy as np
import pytest

from map_maker.terrain.pipeline.planet_cover import (
    COVER_CLASSES,
    COVER_GROUPS,
    LandCover,
    LocalClimate,
    cover_classes,
    land_cover,
    river_belt_m,
)

RADIUS = 6.0e6


def _grid(lon0: float, lat0: float, count: int, step_deg: float) -> np.ndarray:
    """Unit vectors on a (count, count) longitude-latitude grid from its south-west corner."""
    lon = np.radians(lon0 + step_deg * np.arange(count))
    lat = np.radians(lat0 + step_deg * np.arange(count))
    glon, glat = np.meshgrid(lon, lat[::-1])
    return np.stack(
        (np.cos(glat) * np.cos(glon), np.cos(glat) * np.sin(glon), np.sin(glat)), axis=-1
    )


def _ground(xyz: np.ndarray) -> tuple[LocalClimate, np.ndarray, np.ndarray, np.ndarray]:
    """Climate, slope, terrain position and river belts as smooth functions of position."""
    x, y, z = xyz[..., 0], xyz[..., 1], xyz[..., 2]
    climate = LocalClimate(
        temperature_c=8 + 20 * z,
        warm_season_c=18 + 12 * z,
        precipitation_mm=900 + 700 * np.sin(40 * y),
        pet_mm=800 + 300 * x,
        growing_mm=700 + 600 * np.cos(30 * y),
    )
    slope = 0.2 * (1 + np.sin(90 * x + 50 * z))
    position = np.sin(70 * y - 40 * z)
    river = np.clip(np.sin(120 * y), 0, 1) ** 8
    return climate, slope, position, river


def _cover(xyz: np.ndarray) -> LandCover:
    climate, slope, position, river = _ground(xyz)
    return land_cover(xyz.reshape(-1, 3), RADIUS, climate, slope, position, river, 8e3, 3.5)


def test_the_same_position_has_the_same_cover_in_overlapping_windows() -> None:
    # Two 60 x 60 windows of one level, overlapping by 40 x 40 pixels.
    world = _grid(20.0, 30.0, 80, 0.01)
    a, b = world[:60, :60], world[20:, 20:]
    first, second = _cover(a), _cover(b)
    for name in ("tree", "grass", "bare", "wetland", "dry", "summer"):
        shared_a = getattr(first, name)[20:, 20:]
        shared_b = getattr(second, name)[:40, :40]
        np.testing.assert_array_equal(shared_a, shared_b)


def test_tree_grass_and_bare_ground_share_the_ground() -> None:
    world = _grid(-60.0, -50.0, 120, 1.0)
    cover = _cover(world)
    total = cover.tree + cover.grass + cover.bare
    np.testing.assert_allclose(total, 1.0, atol=1e-12)
    for field in (cover.tree, cover.grass, cover.bare, cover.wetland, cover.dry):
        assert field.min() >= 0.0 and field.max() <= 1.0
    # The fields span the range from desert to forest.
    assert cover.tree.max() > 0.9 and cover.bare.max() > 0.9 and cover.grass.max() > 0.5
    # Ground bare for want of water is part of the bare ground.
    assert np.all(cover.dry <= cover.bare + 1e-12)


def _uniform(shape: tuple[int, ...], **values: float) -> LocalClimate:
    fill = {key: np.full(shape, value) for key, value in values.items()}
    return LocalClimate(**fill)


def test_plant_cover_thins_towards_the_polar_deserts() -> None:
    """Plant cover by warmest-month temperature as in the Circumpolar Arctic
    Vegetation Map's bioclimate subzones (Walker et al. 2005)."""
    xyz = _grid(0.0, 60.0, 40, 0.5).reshape(-1, 3)
    shape = (len(xyz),)
    flat = np.zeros(shape)
    subzones = ((1.5, 0.0, 0.05), (4.0, 0.05, 0.25), (6.0, 0.05, 0.5), (8.0, 0.5, 0.8),
                (10.5, 0.8, 1.0))
    for warm, low, high in subzones:
        climate = _uniform(
            shape, temperature_c=-8.0, warm_season_c=warm, precipitation_mm=600.0, pet_mm=200.0
        )
        cover = land_cover(xyz, RADIUS, climate, flat)
        middle = np.abs(cover.summer - warm) < 0.25
        assert middle.sum() > 20
        plants = float(np.mean(cover.vegetated[middle]))
        assert low <= plants <= high, (warm, plants)
        # Polar deserts are bare from cold, not from want of water, and treeless.
        assert np.all(cover.dry < 0.01)
        assert not np.any(cover.tree[cover.summer < 9])


def test_river_belts_water_drylands_but_change_nothing_in_humid_land() -> None:
    xyz = _grid(10.0, 10.0, 30, 0.3).reshape(-1, 3)
    shape = (len(xyz),)
    flat = np.zeros(shape)
    for rain, greener in ((150.0, True), (2500.0, False)):
        climate = _uniform(
            shape, temperature_c=24.0, warm_season_c=30.0, precipitation_mm=rain,
            pet_mm=1500.0,
        )
        away = land_cover(xyz, RADIUS, climate, flat)
        within = land_cover(xyz, RADIUS, climate, flat, river=np.ones(shape))
        if greener:
            assert np.mean(within.vegetated) > np.mean(away.vegetated) + 0.3
        else:
            np.testing.assert_array_equal(within.tree, away.tree)
    # A belt is about a meander wavelength: 1.7 km for 1,000 m^3/s.
    assert river_belt_m(np.array([1000.0]))[0] == pytest.approx(1676, rel=0.01)


def _classes(
    climate: LocalClimate, tree: float, plants: float, summer: float, aridity: float = 1.0,
    height_m: float = 200.0, ice: bool = False,
) -> str:
    shape = climate.temperature_c.shape
    full = np.ones(shape)
    cover = LandCover(
        tree * full, (plants - tree) * full, (1 - plants) * full, 0 * full, 0 * full,
        summer * full, aridity * full, 0 * full, 0 * full,
    )
    found = cover_classes(
        cover, climate, full > 0, np.full(shape, ice), height_m * full, 6.5
    )
    return COVER_CLASSES[int(found[0])]


def test_classes_follow_cover_within_thermal_zones() -> None:
    def climate(t: float, warm: float, rain: float, warm_half: float | None = None) -> LocalClimate:
        values = {"temperature_c": t, "warm_season_c": warm, "precipitation_mm": rain,
                  "pet_mm": 800.0}
        if warm_half is not None:
            values["growing_mm"] = warm_half
        return _uniform((1,), **values)

    tropics = climate(26.0, 28.0, 2500.0)
    assert _classes(tropics, 0.9, 1.0, 28.0, 3.0) == "tropical rainforest"
    # A long dry half-year: seasonal forest, savanna, then grassland and desert.
    monsoon = climate(26.0, 30.0, 1200.0, 2100.0)
    assert _classes(monsoon, 0.9, 1.0, 30.0) == "tropical seasonal forest"
    assert _classes(monsoon, 0.3, 1.0, 30.0) == "savanna"
    assert _classes(monsoon, 0.0, 0.6, 30.0) == "dry grassland and thorn scrub"
    assert _classes(monsoon, 0.0, 0.05, 30.0) == "desert"
    # Summer-dry temperate land.
    mediterranean = climate(16.0, 24.0, 700.0, 250.0)
    assert _classes(mediterranean, 0.6, 1.0, 24.0) == "mediterranean woodland and scrub"
    assert _classes(climate(10.0, 20.0, 900.0), 0.6, 1.0, 20.0) == "temperate broadleaf forest"
    assert _classes(climate(10.0, 18.0, 2500.0), 0.9, 1.0, 18.0, 2.5) == "temperate rainforest"
    assert _classes(climate(10.0, 20.0, 400.0), 0.0, 0.5, 20.0) == "steppe"
    assert _classes(climate(-3.0, 16.0, 500.0), 0.8, 1.0, 16.0) == "taiga"
    assert _classes(climate(-3.0, 16.0, 200.0), 0.0, 0.1, 16.0) == "cold desert"
    # Cold ground: tundra, polar barren, alpine, ice.
    arctic = climate(-12.0, 6.0, 300.0)
    assert _classes(arctic, 0.0, 0.5, 6.0) == "tundra"
    assert _classes(arctic, 0.0, 0.0, 2.0) == "polar barren"
    assert _classes(climate(-2.0, 6.0, 900.0), 0.0, 0.5, 6.0, height_m=2500.0) == "alpine"
    assert _classes(climate(-25.0, -2.0, 100.0), 0.0, 0.0, -2.0) == "ice"
    assert _classes(climate(10.0, 20.0, 900.0), 0.6, 1.0, 20.0, ice=True) == "ice"


def test_every_class_belongs_to_one_group() -> None:
    grouped = [name for names in COVER_GROUPS.values() for name in names]
    assert sorted(grouped) == sorted(COVER_CLASSES[1:])


def test_river_belts_cover_their_width_at_any_pixel_size() -> None:
    from map_maker.terrain.adapters.planet_natural import RiverLine, draw_belts

    # A river 20 km down its valley whose belt is 300 m wide, straight and winding,
    # on pixels finer and coarser than the belt.
    for pixel_m in (25.0, 100.0, 400.0, 1000.0):
        size = int(30e3 / pixel_m)
        along = np.linspace(5e3, 25e3, 50) / pixel_m
        for swing, within in ((0.0, 0.05), (0.15, 0.1)):
            across = size / 2 + 0.3 + swing * (along - along[0]) * np.sin(np.linspace(0, 6, 50))
            path = np.stack((along, across), axis=1)
            length_m = np.hypot(*np.diff(path, axis=0).T).sum() * pixel_m
            line = RiverLine(path, np.arange(50, dtype=np.int64))
            share = draw_belts([line], np.full(50, 300.0 / pixel_m), (size, size))
            assert share.max() <= 1.0
            assert share.sum() * pixel_m**2 == pytest.approx(300.0 * length_m, rel=within)


def test_only_rivers_that_run_all_year_have_belts() -> None:
    from map_maker.terrain.adapters.planet_natural import RiverLine, draw_belts

    # Twenty nodes 1 km apart on 100 m pixels; the upper ten run dry part of the year.
    path = np.stack((np.linspace(20.0, 210.0, 20), np.full(20, 50.3)), axis=1)
    line = RiverLine(path, np.arange(20, dtype=np.int64))
    widths = np.full(20, 3.0)
    dry = np.arange(20) < 10
    full = draw_belts([line], widths, (100, 240)).sum()
    perennial = draw_belts([line], widths, (100, 240), dry).sum()
    assert perennial == pytest.approx(full * 10 / 19, rel=0.1)
