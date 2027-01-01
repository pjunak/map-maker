# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Whole-planet relief: mesh geometry, erosion invariants, geology, climate and builds."""

import hashlib
import json
from dataclasses import replace
from math import pi
from pathlib import Path

import numpy as np
import pytest
import rasterio
from jsonschema import Draft202012Validator
from PIL import Image

from benchmarks.planet.sample_geology import sample_recipe
from benchmarks.planet.synthetic_world import WorldSpec, build_world
from map_maker.terrain.adapters.build_identity import file_sha256
from map_maker.terrain.adapters.planet_load import read_planet_parent, read_planet_result
from map_maker.terrain.adapters.world_geology import read_geology, write_geology
from map_maker.terrain.application.planet import build_planet, input_identity
from map_maker.terrain.application.world import open_world
from map_maker.terrain.domain.planet import PlanetClimateSettings, PlanetSettings
from map_maker.terrain.domain.wonders import WonderSettings
from map_maker.terrain.pipeline.control import CancellationToken, GenerationCancelled
from map_maker.terrain.pipeline.planet import generate_planet
from map_maker.terrain.pipeline.planet_climate import boundary_currents, simulate_climate
from map_maker.terrain.pipeline.planet_evolution import (
    STEEP_STEEPNESS,
    calibrated_relief,
    evolve,
    river_length_scale,
    route,
)
from map_maker.terrain.pipeline.planet_forcing import (
    Forcing,
    coast_distance,
    geology_regions,
    land_on_mesh,
)
from map_maker.terrain.pipeline.planet_kernels import accumulate, laplacian, priority_flood
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_metrics import compass_share, non_descending_receivers
from map_maker.terrain.pipeline.planet_scarps import Tepuis
from map_maker.terrain.pipeline.planet_wonders import Chasms

ROOT = Path(__file__).resolve().parents[1]
RADIUS = 6.371e6
FAST = PlanetSettings(
    nodes=12_000, duration_myr=6.0, step_kyr=250.0, calibration_iterations=1, climate_passes=1
)


@pytest.fixture(scope="module")
def mesh() -> SphereMesh:
    return build_mesh(4000, RADIUS, 3)


@pytest.fixture(scope="module")
def world_path(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build_world(WorldSpec(seed=7, columns=512), tmp_path_factory.mktemp("w"), "w")


def test_mesh_covers_the_sphere_with_symmetric_neighbours(mesh: SphereMesh) -> None:
    assert mesh.area_m2.sum() == pytest.approx(4 * pi * RADIUS**2, rel=1e-9)
    assert len(mesh.triangles) == 2 * mesh.size - 4  # Euler: closed triangulated sphere
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    forward = set(zip(src.tolist(), mesh.nbr.tolist(), strict=True))
    assert all((b, a) in forward for a, b in forward)
    assert np.all(mesh.length_m > 0)
    assert np.all(mesh.weight > -1e-9)  # Delaunay: opposite angles sum to at most pi
    water = np.zeros(mesh.size, dtype=bool)
    lap = laplacian(
        np.full(mesh.size, 7.0), water, mesh.ptr, mesh.nbr, mesh.weight, mesh.area_m2, 0.0
    )
    assert np.max(np.abs(lap)) < 1e-12
    assert np.array_equal(build_mesh(4000, RADIUS, 3).xyz, mesh.xyz)
    assert not np.array_equal(build_mesh(4000, RADIUS, 4).xyz, mesh.xyz)


def test_flooded_routing_drains_every_land_node_to_water(mesh: SphereMesh) -> None:
    rng = np.random.default_rng(1)
    water = mesh.xyz[:, 2] < -0.2
    h = np.where(water, 0.0, 100 * rng.random(mesh.size))
    filled, parent = priority_flood(h, water, mesh.ptr, mesh.nbr, 1e-3)
    assert np.all(filled >= h)
    assert np.all(parent[~water] >= 0)
    flow = route(mesh, h, water)
    assert non_descending_receivers(flow.filled, flow.receiver, water) == 0
    outlets = (~water) & water[np.maximum(flow.receiver, 0)]
    total = accumulate(flow.order, flow.receiver, water, np.where(water, 0.0, mesh.area_m2))
    assert total[outlets].sum() == pytest.approx(mesh.area_m2[~water].sum(), rel=1e-12)


def test_breaching_lowers_sills_until_every_land_node_drains(mesh: SphereMesh) -> None:
    from map_maker.terrain.pipeline.planet_kernels import priority_breach, steepest_receivers

    rng = np.random.default_rng(1)
    water = mesh.xyz[:, 2] < -0.2
    h = np.where(water, 0.0, 100 * rng.random(mesh.size))
    unset = np.full(mesh.size, -1, np.int64)
    for sea in (0.0, 50.0):
        level = np.where(water, sea, h)
        breached = priority_breach(level, water, mesh.ptr, mesh.nbr, 1e-3)
        receiver, _ = steepest_receivers(breached, water, mesh.ptr, mesh.nbr, mesh.length_m, unset)
        assert np.all(receiver[~water] >= 0)  # every land node drains
        assert np.array_equal(breached[water], level[water])
        # Sills are lowered instead of depressions raised; only ground below a
        # fixed outlet fills up to it.
        above = ~water & (h > sea + 1)
        assert np.all(breached[above] <= h[above]) and np.any(breached[above] < h[above])
        assert np.all(breached[~water] > sea)

    # Ground that must keep a least height is an obstacle too: nothing cuts it lower.
    level = np.where(water, 0.0, h)
    banks = ~water & (rng.random(mesh.size) < 0.1)
    least = np.where(banks, level, -np.inf)
    breached = priority_breach(level, water, mesh.ptr, mesh.nbr, 1e-3, least)
    receiver, _ = steepest_receivers(breached, water, mesh.ptr, mesh.nbr, mesh.length_m, unset)
    assert np.all(receiver[~water] >= 0)
    assert np.all(breached >= least)


def test_planet_keeps_the_coast_and_builds_descending_unbiased_rivers(world_path: Path) -> None:
    world = open_world(world_path)
    settings = PlanetSettings(nodes=20_000, duration_myr=5.0, step_kyr=250.0, climate_passes=0)
    result = generate_planet(world, settings)
    land = result.land
    assert np.all(result.elevation_m[land] >= 1.0)
    assert np.all(result.elevation_m[~land] < 0.0)
    assert result.metrics["non_descending_receivers"] == 0
    assert compass_share(result.mesh, result.flow.receiver, land) == pytest.approx(0.25, abs=0.04)
    assert result.climate is None
    again = generate_planet(world, settings)
    assert np.array_equal(result.elevation_m, again.elevation_m)
    other = generate_planet(world, replace(settings, seed=1))
    assert not np.array_equal(result.elevation_m, other.elevation_m)


def test_a_coarse_mesh_stands_as_high_as_a_fine_one() -> None:
    """Each edge of a coarse mesh stands for the river and headwaters it does not resolve."""
    means = []
    for nodes in (200_000, 800_000):
        mesh = build_mesh(nodes, RADIUS, 2)
        land = mesh.xyz[:, 2] > np.cos(np.radians(25))
        forcing = Forcing(
            np.where(land, 1e-3, 0.0), np.zeros(mesh.size), np.full(mesh.size, 3.3e-6), land
        )
        run = evolve(
            mesh, ~land, forcing, np.where(land, 10.0, 0.0), steps=100, step_yr=2e5,
            area_exponent=0.45, process_area_m2=40e6, length_scale=river_length_scale(mesh),
            steep_steepness=STEEP_STEEPNESS,
        )
        means.append(np.average(run.elevation[land], weights=mesh.area_m2[land]))
    assert means[0] / means[1] == pytest.approx(1.0, abs=0.04)


def test_steep_channels_erode_faster_than_in_proportion_to_slope() -> None:
    """Relief grows as uplift where channels are gentle, as its square root where steep."""
    mesh = build_mesh(50_000, RADIUS, 2)
    land = mesh.xyz[:, 2] > np.cos(np.radians(25))
    means = {}
    for steep in (np.inf, 1.0):
        for uplift in (1e-3, 4e-3):
            forcing = Forcing(
                np.where(land, uplift, 0.0), np.zeros(mesh.size), np.full(mesh.size, 3.3e-6), land
            )
            run = evolve(
                mesh, ~land, forcing, np.where(land, 10.0, 0.0), steps=200, step_yr=2e5,
                area_exponent=0.45, process_area_m2=600e6, steep_steepness=steep,
            )
            assert run.mean_change_m_per_yr < 1e-9
            means[steep, uplift] = np.average(run.elevation[land], weights=mesh.area_m2[land])
    assert means[np.inf, 4e-3] / means[np.inf, 1e-3] == pytest.approx(4.0, rel=0.02)
    assert means[1.0, 4e-3] / means[1.0, 1e-3] == pytest.approx(2.0, rel=0.1)


def test_steep_channels_keep_their_concavity() -> None:
    """Under even uplift, headwaters and trunks settle at one channel steepness,
    S (A + A0)^m, whether channels erode in proportion to slope or to its square."""
    mesh = build_mesh(50_000, RADIUS, 2)
    land = mesh.xyz[:, 2] > np.cos(np.radians(25))
    m, process = 0.45, 40e6
    for uplift in (1e-4, 3e-3):
        forcing = Forcing(
            np.where(land, uplift, 0.0), np.zeros(mesh.size), np.full(mesh.size, 3.3e-6), land
        )
        run = evolve(
            mesh, ~land, forcing, np.where(land, 10.0, 0.0), steps=300, step_yr=2e5,
            area_exponent=m, process_area_m2=process, steep_steepness=STEEP_STEEPNESS,
        )
        flow = run.flow
        rivers = np.flatnonzero(land & (flow.receiver >= 0))
        drop = run.elevation[rivers] - run.elevation[flow.receiver[rivers]]
        steepness = drop / flow.distance_m[rivers] * (flow.area_m2[rivers] + process) ** m
        assert np.median(steepness) > (STEEP_STEEPNESS if uplift > 1e-3 else 0.0)
        low, high = np.percentile(steepness, (5, 95))
        assert high / low < 1.05


def test_geology_intent_is_calibrated_while_erosion_shapes_the_relief(world_path: Path) -> None:
    world = open_world(world_path)
    recipe = sample_recipe(world_path)
    mesh = build_mesh(30_000, world.project.frame.radius_km * 1000, 2)
    land = land_on_mesh(world, mesh)
    coast = coast_distance(mesh, land)
    regions = geology_regions(world, recipe, mesh, land)
    assert np.all(regions.region[~land] == -1)
    relief = calibrated_relief(
        mesh, land, coast, regions, np.ones(mesh.size), seed=1, highland_seed=2,
        erodibility=4e-6, steps=40,
        step_yr=2.5e5, area_exponent=0.45, process_area_m2=1e10, iterations=2,
    )
    assert non_descending_receivers(relief.run.elevation, relief.run.flow.receiver, ~land) == 0
    final = {r.name: r for r in relief.iterations[-1]}
    errors = [
        abs(r.measured_m - r.target_m) / r.target_m
        for r in final.values()
        if r.target_m is not None and r.measured_m is not None
    ]
    assert np.median(errors) < 0.15
    young = [r.measured_m for n, r in final.items() if n.endswith("young belt")]
    worn = [r.measured_m for n, r in final.items() if n.endswith("worn belt")]
    assert all(v is not None for v in young + worn)
    assert min(v for v in young if v is not None) > max(v for v in worn if v is not None)


def test_climate_controls_windward_rain_shadow_and_water_budget() -> None:
    mesh = build_mesh(40_000, RADIUS, 9)
    lon, lat = np.rad2deg(mesh.lon), np.rad2deg(mesh.lat)
    # A mid-latitude continent in the westerlies with a north-south range at 0 degrees.
    land = (np.abs(lat - 47) < 15) & (np.abs(lon) < 35)
    ridge = 3000 * np.exp(-((lon / 4) ** 2))
    coast = coast_distance(mesh, land)
    band = land & (np.abs(lat - 47) < 7)
    west, east = band & (lon > -12) & (lon < -3), band & (lon > 3) & (lon < 12)
    with_range = simulate_climate(mesh, np.where(land, 200 + ridge, 0.0), land, coast)
    flat = simulate_climate(mesh, np.where(land, 200.0, 0.0), land, coast)
    rain = with_range.precipitation_mm
    assert rain[west].mean() > 1.3 * rain[east].mean()
    assert rain[east].mean() < flat.precipitation_mm[east].mean()
    weight = mesh.area_m2 * land
    assert float(np.sum(rain * weight) / weight.sum()) == pytest.approx(800.0)
    assert np.all((with_range.runoff_mm >= 0) & (with_range.runoff_mm <= rain + 1e-9))
    top = band & (np.abs(lon) < 1.5)
    assert with_range.temperature_c[top].mean() < flat.temperature_c[top].mean() - 15
    # Retrograde rotation reverses the zonal winds and therefore the rain shadow.
    mirrored = simulate_climate(
        mesh, np.where(land, 200 + ridge, 0.0), land, coast,
        PlanetClimateSettings(prograde_rotation=False),
    )
    assert mirrored.precipitation_mm[east].mean() > mirrored.precipitation_mm[west].mean()


def test_a_tall_range_rains_on_its_windward_slope_more_than_on_its_crest() -> None:
    mesh = build_mesh(40_000, RADIUS, 9)
    lon, lat = np.rad2deg(mesh.lon), np.rad2deg(mesh.lat)
    land = (np.abs(lat - 47) < 15) & (np.abs(lon) < 35)
    coast = coast_distance(mesh, land)
    band = land & (np.abs(lat - 47) < 7)
    ridge = 5000 * np.exp(-((lon / 4) ** 2))
    rain = simulate_climate(mesh, np.where(land, 200 + ridge, 0.0), land, coast).precipitation_mm
    # Low-level air rises only about 700 m over a range at 7 m/s and flows round the
    # rest of it, so the 5 km crest gets about half the rain of the windward slope at
    # 1.5 km (it got nine tenths when all the air was lifted over).
    crest = band & (np.abs(lon) < 1.5)
    slope = band & (lon > -7) & (lon < -3)
    assert rain[crest].mean() < 0.65 * rain[slope].mean()


def test_islands_off_a_cold_coast_share_its_cold_current() -> None:
    mesh = build_mesh(40_000, RADIUS, 9)
    lon, lat = np.rad2deg(mesh.lon), np.rad2deg(mesh.lat)
    land = (np.abs(lat - 22) < 18) & (lon > -20) & (lon < 40)
    for island_lat in np.arange(12, 34, 3.0):
        land |= np.hypot(lon + 24, lat - island_lat) < 0.9
    coast = coast_distance(mesh, land)
    anomaly = boundary_currents(mesh, land, coast)
    # Off the west coast in the subtropics the current is cold everywhere: the
    # islands' lee and the strait behind them took the nearest coast's direction
    # and were warmed (15 % of nodes, up to 2.4 C).
    near = (coast < 300e3) & (lon < -15) & (lon > -35) & (lat > 15) & (lat < 30)
    assert near.sum() > 100
    assert np.all(anomaly[near] <= 0.0)
    assert anomaly[near].mean() < -2.0
    east = ~land & (coast < 300e3) & (lon > 40) & (lat > 20) & (lat < 35)
    assert np.all(anomaly[east] >= 0.0) and anomaly[east].mean() > 0.5


def test_settings_reject_unsupported_requests() -> None:
    for bad in (
        {"nodes": 10},
        {"seed": -1},
        {"duration_myr": 0.0},
        {"step_kyr": 5000.0, "duration_myr": 1.0},
        {"climate_passes": 9},
        {"erodibility": float("nan")},
    ):
        with pytest.raises(ValueError):
            PlanetSettings(**bad)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        PlanetClimateSettings(pole_sst_c=40.0)
    for wrong in (
        {"random": True},
        {"random": ["crater"]},
        {"random": ("crater", "crater")},
        {"random": ("dragon",)},
        {"age_myr": -1.0},
        {"age_myr": 1e6},
        {"age_myr": True},
    ):
        with pytest.raises(ValueError):
            WonderSettings(**wrong)  # type: ignore[arg-type]


def test_wonder_kinds_are_chosen_by_name_or_all() -> None:
    from map_maker.terrain.domain.wonders import WONDER_KINDS, wonder_kinds

    assert wonder_kinds("all") == WONDER_KINDS
    assert wonder_kinds(" Chasm, crater ") == ("crater", "chasm")  # catalog order
    assert wonder_kinds("") == ()
    with pytest.raises(ValueError, match="dragon"):
        wonder_kinds("crater,dragon")
    # The public schemas list exactly the catalog's kinds.
    root = Path(__file__).parents[1] / "schemas/world"
    placed = json.loads((root / "wonders-v2.schema.json").read_text(encoding="utf-8"))
    build = json.loads((root / "planet-build-v2.schema.json").read_text(encoding="utf-8"))
    kind = placed["properties"]["wonders"]["items"]["properties"]["kind"]
    assert tuple(kind["enum"]) == WONDER_KINDS
    random = build["properties"]["wonder_settings"]["properties"]["random"]
    assert tuple(random["items"]["enum"]) == WONDER_KINDS


def test_planet_build_publishes_verified_world_aligned_products(
    world_path: Path, tmp_path: Path
) -> None:
    geology = tmp_path / "w.geology.json"
    write_geology(sample_recipe(world_path), geology, None)
    manifest_path = build_planet(world_path, tmp_path / "planet", geology, FAST, width=256)
    target = manifest_path.parent
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    schema = json.loads(
        (ROOT / "schemas/world/planet-build-v2.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(manifest)
    for name, record in manifest["outputs"].items():
        assert file_sha256(target / name) == record["sha256"]
    assert {"atlas.png", "precipitation.png", "temperature.png", "input.geology.json"} <= set(
        manifest["outputs"]
    )
    recipe = sample_recipe(world_path)
    assert manifest["inputs"] == {**input_identity(recipe.world, recipe), "wonders_sha256": None}
    assert manifest["wonder_settings"] == {"random": [], "age_myr": 0.0}
    assert {"atlas.png", "relief.png", "precipitation.png", "temperature.png", "cover.png"} <= set(
        manifest["outputs"]
    )
    assert not (target / "manifest.pending").exists()
    with np.load(target / "planet.npz", allow_pickle=False) as archive:
        land = archive["land"]
        assert np.all(archive["elevation_m"][land] >= 1.0)
        assert "biome" not in archive.files
        assert archive["xyz"].shape == (FAST.nodes, 3)
        ice, balance = archive["ice_m"], archive["ice_balance_m"]
        assert np.all(np.isfinite(ice)) and np.all(ice >= 0) and not ice[~land].any()
        assert np.all(np.isfinite(balance))
    assert 0.0 <= manifest["climate"]["ice_sheet_share"] <= 1.0
    reopened = read_planet_parent(target)
    loaded = reopened.parent
    assert loaded.ice is not None
    assert np.allclose(loaded.ice.thickness_m, ice)
    # Without wonders the planet is its own base, and tiles start from it.
    assert reopened.base_sha256 == manifest["base_sha256"] != manifest["build_sha256"]
    assert np.array_equal(reopened.tiles.surface_m, loaded.surface_m)
    with rasterio.open(target / "elevation.tif") as tif:
        assert (tif.width, tif.height) == (256, 128)
        assert tif.crs is not None and "6371000" in tif.crs.to_wkt()
        assert tif.transform.c == pytest.approx(-180.0)
        values = tif.read(1)
        assert np.isfinite(values).all() and values.max() > 0 > values.min()
    rivers = json.loads((target / "rivers.geojson").read_text(encoding="utf-8"))
    assert rivers["type"] == "FeatureCollection"
    assert len(rivers["features"]) == manifest["rivers"]["features"] > 0
    with pytest.raises(FileExistsError):
        build_planet(world_path, target, geology, FAST, width=256)
    # Saved themes can be shown in other projections; changed files are refused.
    from map_maker.terrain.adapters.map_projection import MapProjection
    from map_maker.terrain.application.planet_views import export_view

    view = export_view(
        target, tmp_path / "globe.png", "relief", MapProjection("globe", 10.0, 20.0), 128,
        graticule=True,
    )
    with Image.open(view) as image:
        assert image.size == (128, 128)
    wide = export_view(target, tmp_path / "wide.png", "relief", MapProjection("globe"), 64,
                       width=112)
    with Image.open(wide) as image:
        assert image.size == (112, 64)
    with pytest.raises(ValueError, match="View sizes"):
        export_view(target, tmp_path / "thin.png", "relief", MapProjection("globe"), 64,
                    width=8)
    with pytest.raises(FileExistsError):
        export_view(target, view, "relief", MapProjection("globe"), 128)
    with pytest.raises(ValueError, match="Unknown view"):
        export_view(target, tmp_path / "x.png", "political", MapProjection("globe"), 128)
    with pytest.raises(ValueError, match="zoom"):  # the world map alone zooms to 16x
        export_view(target, tmp_path / "x.png", "relief", MapProjection("globe", zoom=17.0), 128)
    # A saved theme becomes a 3D globe model with the build's image inside, unchanged.
    from test_globe_model import read_glb

    from map_maker.cli import main
    from map_maker.terrain.application.planet_views import export_globe

    globe = tmp_path / "relief.glb"
    assert main(["world", "globe", str(target), "--theme", "relief", "--output", str(globe)]) == 0
    model = read_glb(globe.read_bytes())
    assert model.image(0) == (target / "relief.png").read_bytes()
    assert model.document["nodes"][0]["extras"]["build_sha256"] == manifest["build_sha256"]
    with pytest.raises(FileExistsError):
        export_globe(target, globe, "relief")
    with pytest.raises(ValueError, match=r".glb"):
        export_globe(target, tmp_path / "relief.png", "relief")
    # A saved theme can also turn once as an animated image.
    from map_maker.terrain.application.planet_views import export_spin

    spin = tmp_path / "relief.webp"
    assert main(["world", "spin", str(target), "--theme", "relief", "--pixels", "64",
                 "--frames", "8", "--output", str(spin)]) == 0
    with Image.open(spin) as image:
        assert getattr(image, "n_frames", 1) == 8 and image.size == (64, 64)
    with pytest.raises(FileExistsError):
        export_spin(target, spin, "relief", MapProjection("globe"), 64, frames=8)
    with pytest.raises(ValueError, match="webp"):
        export_spin(target, tmp_path / "relief-spin.png", "relief", MapProjection("globe"), 64,
                    frames=8)
    with pytest.raises(ValueError, match="turns"):
        export_spin(target, tmp_path / "flat.webp", "relief", MapProjection("equirectangular"),
                    64, frames=8)
    (target / "relief.png").write_bytes(b"changed")
    with pytest.raises(ValueError, match="changed"):
        export_view(target, tmp_path / "y.png", "relief", MapProjection("globe"), 128)


def test_thematic_maps_cover_plates_basins_geology_and_sea_floor(world_path: Path) -> None:
    from map_maker.terrain.adapters.map_thematic import (
        PROVINCES,
        drainage_roots,
        geology_provinces,
    )
    from map_maker.terrain.adapters.map_views import THEME_BY_ID
    from map_maker.terrain.adapters.planet_maps import PlanetMaps

    # Drainage roots follow receivers to the sea or to a closed-basin sink.
    receiver = np.array([-1, 0, 1, 3, 3, 2])
    assert drainage_roots(receiver).tolist() == [0, 0, 0, 3, 3, 0]
    result = generate_planet(open_world(world_path), FAST)
    province = geology_provinces(result)
    assert np.all(province[~result.land] == -1)
    assert set(np.unique(province[result.land]).tolist()) <= set(range(len(PROVINCES)))
    maps = PlanetMaps(result, 256, 25_000.0)
    for theme in ("plates", "seafloor", "basins", "geology"):
        assert maps.draw(THEME_BY_ID[theme].label).size == (256, 128)


def test_planet_maps_are_drawn_once_when_first_asked_for(
    world_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from concurrent.futures import ThreadPoolExecutor

    from map_maker.terrain.adapters import planet_maps
    from map_maker.terrain.adapters.map_views import THEME_BY_ID, THEMES

    result = generate_planet(open_world(world_path), FAST)
    drawn: list[str] = []
    for theme_id, paint in planet_maps._PAINTERS.items():  # pyright: ignore[reportPrivateUsage]
        def counted(maps: planet_maps.PlanetMaps, theme_id: str = theme_id,
                    paint: planet_maps.Painter = paint) -> Image.Image:
            drawn.append(theme_id)
            return paint(maps)

        monkeypatch.setitem(
            planet_maps._PAINTERS, theme_id, counted  # pyright: ignore[reportPrivateUsage]
        )
    maps = planet_maps.PlanetMaps(result, 256, 25_000.0)
    # Every registered theme has a painter; this planet has climate, plates and volcanoes.
    assert maps.labels == tuple(theme.label for theme in THEMES)
    assert not drawn and all(maps.image(label) is None for label in maps.labels)
    # A map is drawn when first asked for, once, however many threads ask at the same time.
    rain = THEME_BY_ID["precipitation"].label
    with ThreadPoolExecutor(4) as pool:
        images = list(pool.map(maps.draw, [rain] * 4))
    assert drawn == ["precipitation"] and all(image is images[0] for image in images)
    assert maps.image(rain) is images[0] and maps.draw(rain) is images[0]
    # The volcano map is drawn over the atlas, which is drawn once for both.
    maps.draw(THEME_BY_ID["volcanoes"].label)
    maps.draw(THEME_BY_ID["atlas"].label)
    assert drawn == ["precipitation", "volcanoes", "atlas"]
    for label in maps.labels:
        maps.draw(label)
    assert sorted(drawn) == sorted(theme.id for theme in THEMES)
    with pytest.raises(ValueError, match="no Political map"):
        maps.draw("Political")


def test_cancelled_planet_build_never_looks_complete(world_path: Path, tmp_path: Path) -> None:
    token = CancellationToken()
    seen: list[str] = []

    def progress(fraction: float, message: str) -> None:
        seen.append(message)
        if fraction > 0.2:
            token.cancel()

    with pytest.raises(GenerationCancelled):
        build_planet(
            world_path, tmp_path / "cancelled", None, FAST, width=256, progress=progress,
            cancellation=token,
        )
    assert seen and not (tmp_path / "cancelled" / "manifest.json").exists()


def test_large_meshes_calibrate_on_a_coarse_mesh_then_run_once(
    world_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import map_maker.terrain.pipeline.planet_ground as planet

    monkeypatch.setattr(planet, "CALIBRATION_NODES", 6000)
    # Production meshes resolve the process area (2,500 km2 is ~4 cells at 800k
    # nodes). Keep that ratio here: at ~21,000 km2 per cell, a 2,500 km2 process
    # area would test coarse-mesh dependence instead of calibration transfer.
    settings = PlanetSettings(
        nodes=24_000, duration_myr=8.0, step_kyr=250.0, calibration_iterations=2,
        climate_passes=0, process_area_km2=90_000.0,
    )
    result = generate_planet(open_world(world_path), settings, sample_recipe(world_path))
    # Two coarse corrections then one full-resolution measurement.
    assert len(result.calibration) == 3
    errors = [
        abs(r.measured_m - r.target_m) / r.target_m
        for r in result.calibration[-1]
        if r.target_m is not None and r.measured_m is not None
    ]
    assert np.median(errors) < 0.2
    assert result.metrics["non_descending_receivers"] == 0


def test_lakes_overflow_when_humid_and_close_when_arid() -> None:
    from map_maker.terrain.pipeline.planet_lakes import balance_lakes

    mesh = build_mesh(30_000, RADIUS, 5)
    lat, lon = np.rad2deg(mesh.lat), np.rad2deg(mesh.lon)
    land = (np.abs(lat) < 30) & (np.abs(lon) < 30)
    coast = coast_distance(mesh, land)
    # A 500 m plateau behind a coastal ramp, with a 300 m deep central basin.
    pit = np.exp(-((lat / 5) ** 2 + (lon / 5) ** 2))
    plateau = 1 + 499 * np.clip(coast / 3e5, 0, 1)
    ground = np.where(land, plateau - 300 * pit, 0.0)
    humid = balance_lakes(mesh, land, ground, np.full(mesh.size, 1500.0), np.full(mesh.size, 900.0))
    arid = balance_lakes(mesh, land, ground, np.full(mesh.size, 15.0), np.full(mesh.size, 2200.0))
    centre = int(np.argmin(np.where(land, lat**2 + lon**2, np.inf)))
    for lakes in (humid, arid):
        assert lakes.lake[centre] >= 0
        assert np.all(lakes.lake[~land] == -1)
        sink = ~land | (lakes.lake >= 0)
        assert non_descending_receivers(lakes.surface_m, lakes.flow.receiver, sink) == 0
    wet, dry = humid.lake[centre], arid.lake[centre]
    assert not humid.endorheic[wet] and arid.endorheic[dry]
    assert arid.area_m2[dry] < humid.area_m2[wet]
    assert arid.level_m[dry] < humid.level_m[wet]
    # A closed lake balances its inflow with evaporation (to one node of area).
    evaporation = 2.2 * arid.area_m2[dry]
    inflow = 0.015 * mesh.area_m2[(arid.flow.receiver >= -1) & land].sum()
    assert evaporation <= inflow * 1.2
    # Its water never reaches the sea; the humid lake passes its surplus on.
    assert arid.discharge_m3_s[land & (arid.lake < 0)].max() < humid.discharge_m3_s[land].max()


def test_ice_sheets_hold_no_young_lakes() -> None:
    from map_maker.terrain.pipeline.planet_lakes import young_depressions

    mesh = build_mesh(8_000, RADIUS, 2)
    land = np.ones(mesh.size, dtype=bool)
    coast = np.full(mesh.size, 1e6)
    flat = np.full(mesh.size, 200.0)
    scoured = np.ones(mesh.size)
    ice_free = young_depressions(mesh, land, coast, None, scoured, None, None, flat, 1)
    assert ice_free.max() > 0
    # Under an ice sheet depressions hold ice, not lakes; beside it they stay.
    sheet = np.where(mesh.xyz[:, 2] > 0, 1500.0, 0.0)
    iced = young_depressions(mesh, land, coast, None, scoured, None, sheet, flat, 1)
    assert not iced[sheet > 0].any()
    assert np.array_equal(iced[sheet == 0], ice_free[sheet == 0])


def test_only_ice_of_a_colder_age_scours_lake_basins() -> None:
    from map_maker.terrain.pipeline.planet_lakes import young_depressions

    mesh = build_mesh(60_000, RADIUS, 2)
    land = np.ones(mesh.size, dtype=bool)
    coast = np.full(mesh.size, 1e6)
    north = mesh.xyz[:, 2] > 0
    iced, bare = north.astype(float), np.zeros(mesh.size)

    def depth(glaciated: np.ndarray, height_m: float) -> np.ndarray:
        ground = np.full(mesh.size, height_m)
        return young_depressions(mesh, land, coast, None, glaciated, None, None, ground, 1)

    never, low = depth(bare, 200.0), depth(iced, 200.0)
    # Where no ice stood the ground is as without scour, however cool its summers.
    assert np.array_equal(low[~north], never[~north])
    # Where it stood, basins cover a small share of the lowland, as on Earth's shields.
    dug = (low > never + 1.0)[north]
    assert 0.02 < dug.mean() < 0.25
    # High ground holds none: ice there carves valleys, not lake basins.
    assert np.array_equal(depth(iced, 2000.0), depth(bare, 2000.0))


def test_interior_sags_stay_open_only_in_dry_climates() -> None:
    from map_maker.terrain.pipeline.planet_lakes import INTERIOR_SAG_DEPTH_M, young_depressions

    mesh = build_mesh(8_000, RADIUS, 2)
    land = np.ones(mesh.size, dtype=bool)
    coast = np.full(mesh.size, 1e6)
    flat = np.full(mesh.size, 200.0)

    def depth(wetness: float | None) -> np.ndarray:
        field = None if wetness is None else np.full(mesh.size, wetness)
        return young_depressions(mesh, land, coast, None, None, field, None, flat, 1)

    unknown = depth(None)
    assert 0.5 * INTERIOR_SAG_DEPTH_M < unknown.max() <= INTERIOR_SAG_DEPTH_M
    # A desert keeps its sags whole; where rain matches evaporation they have filled.
    assert np.array_equal(depth(0.1), unknown)
    assert not depth(1.0).any()
    between = depth(0.55)
    assert 0 < between.max() < unknown.max()


def test_fine_meshes_couple_climate_on_coarser_meshes(
    world_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import map_maker.terrain.pipeline.planet_ground as planet

    # Scaled-down stand-ins for the 200k climate and 800k coupling meshes.
    monkeypatch.setattr(planet, "CLIMATE_NODES", 3_000)
    monkeypatch.setattr(planet, "COUPLING_NODES", 6_000)
    settings = replace(FAST, nodes=12_000, climate_passes=2)
    result = generate_planet(open_world(world_path), settings)
    climate = result.climate
    assert climate is not None and result.runoff_weight is not None
    assert result.runoff_weight.shape == (result.mesh.size,)
    for field in (climate.temperature_c, climate.precipitation_mm, climate.runoff_mm):
        assert field.shape == (result.mesh.size,) and np.all(np.isfinite(field))
    land = result.land
    mean = np.average(climate.precipitation_mm[land], weights=result.mesh.area_m2[land])
    assert mean == pytest.approx(settings.climate.mean_land_precip_mm, rel=1e-6)
    # Temperature is recomputed on the full mesh, so it keeps the fine relief's lapse rate.
    high = land & (result.elevation_m > 1500)
    low = land & (result.elevation_m < 300)
    if high.any() and low.any():
        assert climate.temperature_c[high].mean() < climate.temperature_c[low].mean()
    assert result.metrics["non_descending_receivers"] == 0


def test_scale_metrics_measure_rivers_and_mountain_belts(world_path: Path) -> None:
    from benchmarks.planet.scale_metrics import Build, report

    result = generate_planet(open_world(world_path), replace(FAST, climate_passes=0))
    surface = np.where(result.land, result.lakes.surface_m, result.elevation_m)
    metrics = report(
        Build(result.mesh, result.land, surface, result.flow.receiver, result.flow.area_m2)
    )
    rivers = metrics["rivers"]
    assert isinstance(rivers, dict) and rivers["largest_basins"]
    for basin in rivers["largest_basins"]:
        # Main stems are at least as long as a compact basin is wide.
        assert basin["main_stem_km"] >= 0.5 * basin["area_km2"] ** 0.5
    mountains = metrics["mountains"]
    assert isinstance(mountains, dict) and 0 <= mountains["mountain_share_of_land"] <= 1


def test_flexural_basins_fill_to_well_drained_plains() -> None:
    from map_maker.terrain.pipeline.planet_forcing import PLAIN_SLOPE, fill_basins
    from map_maker.terrain.pipeline.planet_kernels import steepest_receivers
    from map_maker.terrain.pipeline.planet_mesh import build_mesh

    mesh = build_mesh(6_000, RADIUS, 4)
    water = mesh.xyz[:, 2] < -0.4
    rng = np.random.default_rng(2)
    h = np.where(water, 0.0, 200 + 1500 * (mesh.xyz[:, 2] + 0.4) + 50 * rng.random(mesh.size))
    centre = np.array([1.0, 0.0, 0.3]) / np.linalg.norm([1.0, 0.0, 0.3])
    depth = np.where(water, 0.0, 1200 * np.clip(1 - np.arccos(mesh.xyz @ centre) / 0.25, 0, 1))
    filled = fill_basins(mesh, water, h, depth, 1, np.zeros(mesh.size))
    outside = ~water & (depth <= 0)
    receiver, distance = steepest_receivers(
        filled, water, mesh.ptr, mesh.nbr, mesh.length_m, np.full(mesh.size, -1, np.int64)
    )
    assert np.all(receiver[~water] >= 0)  # every land node drains (no pits)
    basin = depth > 600

    def roughness(z: np.ndarray) -> float:
        # Departure from the neighbours' mean: none on an even grade, much on rough ground.
        src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
        around = np.bincount(src, z[mesh.nbr], mesh.size) / np.diff(mesh.ptr)
        return float(np.mean(np.abs(z - around)[basin]))

    assert roughness(filled) < roughness(h)  # the basin floor is smoother
    # The plain falls towards where it spills at an alluvial gradient instead
    # of lying level, so rivers crossing it keep a direction at any scale.
    plain = basin & (filled > np.maximum(h - depth, 1.0) + 1.0)
    fall = (filled - filled[receiver]) / np.maximum(distance, 1.0)
    assert plain.sum() > 20 and np.median(fall[plain]) >= 0.9 * PLAIN_SLOPE
    # Outside basins the surface is only raised where closed pits are filled.
    assert np.all(filled[outside] >= h[outside] - 1e-9)


def test_plain_heads_ignore_cell_size_below_300_square_km() -> None:
    from map_maker.terrain.pipeline.planet_forcing import plain_grade

    mesh = build_mesh(4000, 200e3, 4)
    # Isolated land nodes drain straight to the sea. Keep the same regional
    # variation and change only their cell areas on either side of the floor.
    water = np.ones(mesh.size, bool)
    water[::100] = False
    h = np.where(water, 0.0, 50.0)

    def heads(area_km2: float) -> np.ndarray:
        sized = replace(mesh, area_m2=np.full(mesh.size, area_km2 * 1e6))
        return plain_grade(sized, water, h, 42)[~water]

    assert np.array_equal(heads(50), heads(300))
    assert np.any(heads(600) < heads(300))


def test_plains_fall_more_steeply_where_they_drain_less() -> None:
    from map_maker.terrain.pipeline.planet_forcing import (
        PLAIN_AREA_FLOOR_M2,
        PLAIN_HEAD_AREA_M2,
        PLAIN_HEAD_SLOPE,
        PLAIN_SLOPE,
        fill_basins,
    )
    from map_maker.terrain.pipeline.planet_kernels import accumulate, steepest_receivers
    from map_maker.terrain.pipeline.planet_mesh import build_mesh

    # A small world whose cells are about as large as a 3.2M-node Earth-size mesh's.
    mesh = build_mesh(20_000, 600e3, 4)
    water = mesh.xyz[:, 2] < -0.4
    rng = np.random.default_rng(3)
    h = np.where(water, 0.0, 50 + 400 * (mesh.xyz[:, 2] + 0.4) + 20 * rng.random(mesh.size))
    depth = np.where(water, 0.0, 300.0 * (mesh.xyz[:, 2] < 0.6))
    filled = fill_basins(mesh, water, h, depth, 1, np.zeros(mesh.size))
    receiver, distance = steepest_receivers(
        filled, water, mesh.ptr, mesh.nbr, mesh.length_m, np.full(mesh.size, -1, np.int64)
    )
    land = np.flatnonzero(~water)
    order = land[np.argsort(filled[land], kind="stable")]
    cells = accumulate(order, receiver, water, np.ones(mesh.size))
    plain = ~water & (depth > 0) & (receiver >= 0)
    fall = (filled - filled[np.maximum(receiver, 0)]) / np.maximum(distance, 1.0)
    head, trunk = plain & (cells < 1.5), plain & (cells >= 30)
    assert head.sum() > 100 and trunk.sum() > 50
    cell_m2 = float(np.median(mesh.area_m2))
    expected = PLAIN_HEAD_SLOPE * (max(cell_m2, PLAIN_AREA_FLOOR_M2) / PLAIN_HEAD_AREA_M2) ** -0.6
    # Ground drained by small streams falls several times as steeply as big rivers do.
    assert np.median(fall[head]) > 0.5 * expected
    assert np.median(fall[head]) > 2.0 * np.median(fall[trunk]) >= 1.8 * PLAIN_SLOPE


def test_rivers_build_delta_plains_on_low_ground_at_their_mouths() -> None:
    from map_maker.terrain.pipeline.planet_forcing import (
        DELTA_MAX_HEIGHT_M,
        DELTA_MAX_RADIUS_M,
        delta_plains,
        fill_basins,
    )
    from map_maker.terrain.pipeline.planet_mesh import build_mesh

    # A small world whose cells are about as large as a 3.2M-node Earth-size mesh's,
    # its land rising from the sea about 3 m per km, with some hills.
    mesh = build_mesh(20_000, 600e3, 4)
    water = mesh.xyz[:, 2] < -0.4
    rng = np.random.default_rng(5)
    h = np.where(water, 0.0, 2 + 2000 * (mesh.xyz[:, 2] + 0.4) + 20 * rng.random(mesh.size))
    coast = coast_distance(mesh, ~water)
    delta = delta_plains(mesh, water, h)
    held = delta > 0
    # Only low ground near the coast, where big rivers reach the sea.
    assert held.sum() > 50
    assert np.all(h[held] < DELTA_MAX_HEIGHT_M) and np.all(coast[held] < DELTA_MAX_RADIUS_M)
    filled = fill_basins(mesh, water, h, np.zeros(mesh.size), 1, delta)
    full = held & (delta >= h)
    # The delta plain fills from the sea, nearly flat (under 1 m per km on average).
    assert full.sum() > 20
    assert np.median(filled[full]) < 0.5 * np.median(h[full])
    assert np.median(filled[full] / np.maximum(coast[full], 1.0)) < 1e-3


def test_swells_rise_late_but_as_far_as_a_steady_rise_and_plateaus_steadily(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from map_maker.terrain.pipeline import planet_forcing as pf

    mesh = build_mesh(20_000, RADIUS, 5)
    land = mesh.xyz[:, 2] > -0.2
    coast = coast_distance(mesh, land)
    late = pf.procedural_forcing(mesh, land, coast, 11, 12)
    share = pf.SLOW_PULSE_SHARE
    monkeypatch.setattr(pf, "SLOW_PULSE_SHARE", 0.0)
    steady = pf.procedural_forcing(mesh, land, coast, 11, 12)
    assert not steady.pulse_uplift.any()
    # Over a run each node rises as far as it would steadily, mostly late.
    total = late.uplift + pf.PLATEAU_PULSE_FRACTION * late.pulse_uplift
    np.testing.assert_allclose(total, steady.uplift, rtol=1e-9, atol=1e-15)
    pulsed = pf.PLATEAU_PULSE_FRACTION * late.pulse_uplift / np.maximum(total, 1e-12)
    assert np.mean(late.pulse_uplift[land] > 0) > 0.3
    assert share > 0.0 and pulsed[land].max() <= share + 1e-9
    # Plateaus behind great ranges keep rising steadily: without swells nothing pulses.
    monkeypatch.setattr(pf, "SLOW_PULSE_SHARE", share)
    monkeypatch.setattr(pf, "SWELL_UPLIFT", 0.0)
    assert not pf.procedural_forcing(mesh, land, coast, 11, 12).pulse_uplift.any()


def test_platform_basins_sag_between_swells_and_stop_at_ranges(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from map_maker.terrain.pipeline import planet_forcing as pf

    mesh = build_mesh(20_000, RADIUS, 5)
    land = mesh.xyz[:, 2] > -0.2
    coast = coast_distance(mesh, land)
    sagged = pf.procedural_forcing(mesh, land, coast, 11, 12)
    depth, edge = pf.PLATFORM_DEPTH_M, pf.PLATFORM_EDGE
    monkeypatch.setattr(pf, "PLATFORM_DEPTH_M", 0.0)
    level = pf.procedural_forcing(mesh, land, coast, 11, 12)
    platform = land & (sagged.basin_depth_m > level.basin_depth_m + 1.0)
    # Broad basins on a large share of the land, where its swell field is lowest.
    assert platform.sum() > 0.15 * land.sum()
    swell_field = pf.fbm3(mesh.xyz, 11 + 181, 3, 2.0)
    assert np.all(swell_field[platform] <= np.quantile(swell_field[land], edge))
    # Hill country gives way inside them; ranges and flood basalts bound them.
    monkeypatch.setattr(pf, "HILL_UPLIFT", 0.0)
    bare = pf.procedural_forcing(mesh, land, coast, 11, 12)
    full = platform & (sagged.basin_depth_m == depth) & (level.basin_depth_m < 1.0)
    assert full.sum() > 0.05 * land.sum()
    np.testing.assert_allclose(sagged.uplift[full], bare.uplift[full], rtol=1e-12, atol=1e-18)
    assert not np.any(platform & (bare.uplift > 3e-4))
    assert not np.any(platform & (sagged.flood_basalt > 0.25))


def test_fans_fall_away_from_their_range_as_earths_piedmonts_do() -> None:
    from map_maker.terrain.pipeline.planet_forcing import fan_height_m

    # Copernicus GLO-90 below three ranges: median fall 4.1 / 2.4 / 1.9 m per km
    # at 5-10 / 10-20 / 20-40 km from the foot, the plain's own grade by 60 km.
    for near, far, earth in ((5e3, 10e3, 4.1), (10e3, 20e3, 2.4), (20e3, 40e3, 1.9)):
        fall = float((fan_height_m(np.array([near])) - fan_height_m(np.array([far])))[0])
        assert 0.7 * earth < fall / (far - near) * 1e3 < 1.3 * earth
    assert fan_height_m(np.array([60e3, 100e3])).max() == 0.0


def test_basin_plains_rise_in_fans_towards_the_range_beside_them() -> None:
    from map_maker.terrain.pipeline.planet_forcing import fan_height_m, fill_basins
    from map_maker.terrain.pipeline.planet_kernels import steepest_receivers
    from map_maker.terrain.pipeline.planet_mesh import build_mesh

    radius = 500e3  # a small planet whose nodes lie about 12 km apart
    mesh = build_mesh(20_000, radius, 4)
    x = mesh.xyz[:, 0]
    water = mesh.xyz[:, 2] < -0.7
    range_ = ~water & (x > 0.3)
    h = np.where(water, 0.0, np.where(range_, 2000.0, 300.0))
    depth = np.where(water | range_, 0.0, 800.0)
    filled = fill_basins(mesh, water, h, depth, 1, np.zeros(mesh.size))
    receiver, _ = steepest_receivers(
        filled, water, mesh.ptr, mesh.nbr, mesh.length_m, np.full(mesh.size, -1, np.int64)
    )
    assert np.all(receiver[~water] >= 0)
    # Distance from the foot of the range (its edge at x = 0.3), along the sphere.
    foot = radius * (np.arcsin(0.3) - np.arcsin(np.clip(x, -1, 1)))
    plain = ~water & ~range_ & (np.abs(mesh.xyz[:, 1]) < 0.3) & (mesh.xyz[:, 2] > -0.4)
    near = plain & (foot > 6e3) & (foot < 14e3)
    far = plain & (foot > 70e3) & (foot < 90e3)
    rise = float(np.median(filled[near]) - np.median(filled[far]))
    expected = float(fan_height_m(np.array([10e3]))[0])
    assert 0.6 * expected < rise < 1.4 * expected + 20.0
    # Fans raise no range: its flat top only takes the fill's millimetre grade.
    assert np.all(filled[range_] <= h[range_] + 1.0)


def test_sea_floor_ages_away_from_spreading_ridges() -> None:
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_sea_floor import (
        ocean_floor,
        plate_sea_floor_age_myr,
        sea_floor_age_myr,
    )
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

    mesh = build_mesh(20_000, RADIUS, 6)
    # Two large polar caps of land with an ocean between them.
    land = np.abs(mesh.xyz[:, 2]) > 0.6
    coast = coast_distance(mesh, land)
    ocean = ~land
    # Without plates, the ridge runs midway between the continents.
    age = sea_floor_age_myr(mesh, land)
    equator = ocean & (np.abs(mesh.xyz[:, 2]) < 0.05)
    flank = ocean & (np.abs(np.abs(mesh.xyz[:, 2]) - 0.3) < 0.05)
    assert np.median(age[equator]) < np.median(age[flank])
    # With plates, crust is youngest on opening boundaries and ages away from them.
    plates = plate_tectonics(mesh, land, coast, 3)
    frame = plate_sea_floor_age_myr(mesh, ocean, coast, plates, 3)
    if frame is not None:
        ridge = ocean & (plates.boundary_m < mesh.spacing_m) & (plates.convergence < -0.005)
        assert np.median(frame.age_myr[ridge]) < np.median(frame.age_myr[ocean])
        # Transform faults cut the ridges into segments, whose offsets leave fracture zones.
        assert len(np.unique(frame.segment[ocean])) > 1 and frame.jump[ocean].max() > 0.5
    depth = -ocean_floor(mesh, coast, ocean, 3, 4, None, plates)
    assert np.all(depth[ocean] > 0) and np.all(depth[land] == 0)


def test_continental_slopes_differ_along_the_coast_and_rise_to_the_plates_floor(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from typing import Any

    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_sea_margins import Margins
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

    # The margins the floor is drawn with, for their type and lengths.
    margins: list[Margins] = []
    real = sea_floor.continental_margins

    def continental_margins(*args: Any, **kwargs: Any) -> Margins:
        margins.append(real(*args, **kwargs))
        return margins[-1]

    monkeypatch.setattr(sea_floor, "continental_margins", continental_margins)
    # A small planet, so 60,000 nodes stand 29 km apart and resolve the slope.
    mesh = build_mesh(60_000, 2.0e6, 6)
    land = mesh.xyz[:, 2] > 0.5
    coast = coast_distance(mesh, land)
    ocean = ~land
    depth = -sea_floor.ocean_floor(mesh, coast, ocean, 3, 4)
    shallow = land | (depth < 200)
    # Distance past the shelf edge: the outer edge of land and shelf together.
    past = coast_distance(mesh, shallow)
    # Passive margins: the margin type averaged over the coast is under 0.1.
    passive = ocean & (margins[0].kind < 0.1)
    assert passive[coast < 300e3].mean() > 0.5

    def band(near_m: float, far_m: float, where: np.ndarray = ocean) -> np.ndarray:
        return depth[where & ~shallow & (past >= near_m) & (past < far_m)]

    # Slope lengths differ along a coast of one type: on the passive coast they spread
    # by the segment draws (log-normal, sigma 0.7, along 300 km), and so does the depth
    # 25-50 km past the edge from one 30° stretch of coast to another.
    near = passive & (coast < 2 * mesh.spacing_m)
    slope = margins[0].slope_m[near]
    assert np.percentile(slope, 90) > 2 * np.percentile(slope, 10)
    lon = np.degrees(np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0]))
    stretches = [
        float(np.median(band(25e3, 50e3, passive & (lon >= a) & (lon < a + 30))))
        for a in range(-180, 180, 30)
        if band(25e3, 50e3, passive & (lon >= a) & (lon < a + 30)).size >= 10
    ]
    assert len(stretches) >= 6 and max(stretches) - min(stretches) > 500, stretches
    # The upper slope starts gently and steepens, and still reaches the deep floor within
    # 100 km (ADR-0189, P2): on the passive coast, in each 25 km band past the edge, the
    # median lies within Earth's passive-margin quartiles there (ETOPO 2022 on 12 km
    # cells, 100 km coast segments;
    # docs/research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md):
    # 0-25 km 338-1,264 m, 25-50 km 1,188-2,933, 50-75 km 1,875-3,792, 75-100 km 2,333-4,109.
    earth_passive = ((338, 1264), (1188, 2933), (1875, 3792), (2333, 4109))
    for i, (low, high) in enumerate(earth_passive):
        assert low < np.median(band(i * 25e3, (i + 1) * 25e3, passive)) < high
    # The floor deepens over hundreds of kilometres, not at one wall, through the margins'
    # reach. Past 1,000 km on this small planet lie the ridges and their youngest floor, so
    # the depth there follows age: its floor older than 20 Myr lies deeper than the band
    # before it (the whole band's median may not, with each segment's axis on one flank).
    medians = [
        float(np.median(band(near, far)))
        for near, far in ((0, 60e3), (60e3, 200e3), (200e3, 500e3), (500e3, 1000e3), (1000e3, 1e12))
    ]
    assert medians[:4] == sorted(medians[:4])
    frame = sea_floor.plate_sea_floor_age_myr(
        mesh, ocean, coast, plate_tectonics(mesh, land, coast, 3), 3
    )
    assert frame is not None
    assert float(np.median(band(1000e3, 1e12, ocean & (frame.age_myr >= 20)))) > medians[3]
    # Rises start at the slope's foot and follow the margin type (ADR-0189, P2): 200-500 km
    # past the edge the median lies within Earth's quartiles there, from the 150-300 km
    # p25 (3,197 m) to the 300-500 km p75 (5,000 m; ETOPO 2022 on 12 km cells, all sea).
    assert medians[0] < 2500 and 3197 < medians[2] < 5000 and medians[-1] > 4300


def test_plates_classify_boundaries_and_leading_edges_deterministically() -> None:
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_tectonics import PLATE_COUNT, plate_tectonics

    mesh = build_mesh(20_000, RADIUS, 7)
    land = mesh.xyz[:, 0] > 0.3
    coast = coast_distance(mesh, land)
    first = plate_tectonics(mesh, land, coast, 11)
    second = plate_tectonics(mesh, land, coast, 11)
    assert np.array_equal(first.plate, second.plate)
    assert np.array_equal(first.convergence, second.convergence)
    assert 1 < len(np.unique(first.plate)) <= PLATE_COUNT
    # Plates move at Earth-like rates (cm/yr), boundaries both open and close.
    speed = np.hypot(first.velocity_east, first.velocity_north)
    assert 0.001 < np.median(speed) < 0.15
    near = first.boundary_m < 2 * mesh.spacing_m
    assert first.convergence[near].max() > 0 > first.convergence[near].min()
    # The signed across-strike distance flips sign across each boundary.
    assert np.allclose(np.abs(first.across_m), first.boundary_m)
    assert np.all((first.leading >= 0) & (first.leading <= 1))


def _nearest_boundary_seams(mesh: SphereMesh, plate: np.ndarray, far: np.ndarray) -> np.ndarray:
    """Nodes with a neighbour that sees a boundary of another plate pair."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    pair = np.minimum(plate, far) * 1000 + np.maximum(plate, far)
    return np.unique(src[pair[src] != pair[mesh.nbr]])


def test_nothing_one_sided_reaches_where_the_nearest_plate_boundary_changes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from map_maker.terrain.pipeline import planet_forcing as pf
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

    # A small planet, so the mesh is fine against the widths that fade and blend.
    mesh = build_mesh(60_000, 1.5e6, 7)
    land = np.ones(mesh.size, dtype=bool)
    land[np.argmin(mesh.xyz[:, 2])] = False  # one ocean node so coasts exist
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 11)
    seams = _nearest_boundary_seams(mesh, plates.plate, plates.across_plate)
    assert len(seams) > 200
    assert np.all((plates.side >= 0) & (plates.side <= 1))
    assert not plates.side[seams].any() and (plates.side == 1).mean() > 0.3
    # The closing rate is blended, so belts do not change strength at a seam either:
    # the largest step between neighbours is far below the spread of the rates
    # (unblended, it is nine tenths of it).
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    step = np.abs(plates.convergence[src] - plates.convergence[mesh.nbr])
    assert step.max() < 0.25 * np.ptp(plates.convergence)
    # Foreland and intermontane basins lie on one side of a belt and end before a seam.
    monkeypatch.setattr(pf, "PLATFORM_DEPTH_M", 0.0)
    monkeypatch.setattr(pf, "RIFT_DEPTH_M", 0.0)
    basins = pf.procedural_forcing(mesh, land, coast, 11, 12).basin_depth_m
    assert basins.max() > 500 and not basins[seams].any()


def test_old_and_minor_belts_follow_sutures_as_open_arcs() -> None:
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    from map_maker.terrain.pipeline import planet_forcing as pf
    from map_maker.terrain.pipeline.planet_tectonics import fossil_sutures

    mesh = build_mesh(60_000, RADIUS, 7)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    first = fossil_sutures(mesh, 11, 60, 2)
    again = fossil_sutures(mesh, 11, 60, 2)
    np.testing.assert_array_equal(first.across_m, again.across_m)
    # Each generation is its own set of plates.
    assert not np.array_equal(first.across_m, fossil_sutures(mesh, 11, 60, 1).across_m)

    def pieces(ground: np.ndarray) -> int:
        """Separate pieces of ``ground`` larger than a few nodes."""
        joined = ground[src] & ground[mesh.nbr]
        graph = coo_matrix(
            (np.ones(joined.sum()), (src[joined], mesh.nbr[joined])), shape=(mesh.size, mesh.size)
        )
        _, label = connected_components(graph, directed=False)
        return int((np.bincount(label[ground]) > 5).sum())

    shut_in = 0
    for seed in (11, 12, 13):
        sutures = fossil_sutures(mesh, seed, 60, 2)
        line = np.abs(sutures.across_m) < 1.5 * mesh.spacing_m
        belt = line & (sutures.convergence > np.mean(pf.TERRANE_GATE))
        # All sutures together close round their plates; belts stand on part of them.
        assert pieces(~line) > 40
        assert 0.3 < belt.sum() / line.sum() < 0.7
        shut_in += pieces(~belt) - 1
    # A plate closes on its neighbours along part of its edge, so a belt seldom
    # runs all the way round one.
    assert shut_in <= 3


def test_older_belts_rise_slowly_and_give_way_to_younger_structures() -> None:
    from map_maker.terrain.pipeline import planet_forcing as pf

    mesh = build_mesh(60_000, RADIUS, 7)
    land = np.ones(mesh.size, dtype=bool)
    land[np.argmin(mesh.xyz[:, 2])] = False  # one ocean node so coasts exist
    coast = coast_distance(mesh, land)
    none, whole = np.zeros(mesh.size), np.ones(mesh.size)
    free = pf.older_belts(mesh, coast, 11, none, whole)
    # Old orogens rise at a small share of an active belt's rate; minor belts rise
    # at one height along strike (BELT_HEIGHT), falling away across it.
    assert 0.5 * pf.OLD_OROGEN_SHARE < free.old.max() <= pf.OLD_OROGEN_SHARE < 0.1
    standing = free.minor[free.minor > 0.02]
    assert 0.9 * pf.BELT_HEIGHT < standing.max() <= pf.BELT_HEIGHT + 1e-12
    assert np.median(standing) < 0.5 * pf.BELT_HEIGHT
    # A minor belt gives way where an old orogen stands ...
    assert (free.old > 0.5 * pf.OLD_OROGEN_SHARE).sum() > 100
    assert not free.minor[free.old > 0.5 * pf.OLD_OROGEN_SHARE].any()
    # ... and where an active belt does, which leaves the old orogen as it is.
    under = pf.older_belts(mesh, coast, 11, whole, whole)
    assert not under.minor.any()
    np.testing.assert_array_equal(under.old, free.old)
    # A rift cuts both.
    rift = mesh.xyz[:, 0] > 0
    cut = pf.older_belts(mesh, coast, 11, none, np.where(rift, 0.0, 1.0))
    assert not cut.old[rift].any() and not cut.minor[rift].any()
    np.testing.assert_array_equal(cut.old[~rift], free.old[~rift])
    np.testing.assert_array_equal(cut.minor[~rift], free.minor[~rift])


def test_a_rift_is_a_floor_against_its_master_fault_between_broad_flanks() -> None:
    from map_maker.terrain.pipeline import planet_forcing as pf

    across = np.linspace(-400e3, 400e3, 1601)
    half = np.full(across.shape, 30e3)
    valley, floor, flanks = pf.rift_profile(across, half, np.ones(across.shape))
    # The floor lies towards the master fault, here on the positive side: its flat
    # top and its weight are centred RIFT_STEP of the half-width that way ...
    step = pf.RIFT_STEP * 30e3
    np.testing.assert_allclose(valley, across - step)
    top = across[floor == 1.0]
    assert top.min() + top.max() == pytest.approx(2 * step, abs=1e3)
    assert np.average(across, weights=floor) == pytest.approx(step, abs=1e3)
    assert not floor[np.abs(valley) >= 30e3].any()
    # ... between flanks that do not rise on it, are highest at the border faults
    # and fall away over RIFT_FLANK_M: broad rises, not ridges beside the floor.
    assert not flanks[np.abs(valley) <= 0.6 * 30e3].any()
    high, low = flanks[valley > 0], flanks[valley < 0]
    assert high.max() == pytest.approx(1.0, abs=0.01)
    assert low.max() == pytest.approx(pf.RIFT_LOW_FLANK, abs=0.01)
    out = valley >= 30e3
    np.testing.assert_allclose(flanks[out], np.exp(-(valley[out] - 30e3) / pf.RIFT_FLANK_M))
    # Still rising at a sixth of the rate 144 km from the axis, where Earth's stand 220 m.
    assert flanks[np.argmin(np.abs(valley - 144e3))] > 1 / 6
    # Where the master fault changes sides the whole valley steps across.
    other = pf.rift_profile(across, half, -np.ones(across.shape))
    assert np.average(across, weights=other[1]) == pytest.approx(-step, abs=1e3)
    np.testing.assert_allclose(other[1], floor[::-1])
    np.testing.assert_allclose(other[2], flanks[::-1])


def test_big_river_mouths_build_wider_shelves() -> None:
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_sea_floor import delta_shelf_width

    mesh = build_mesh(20_000, RADIUS, 8)
    mouths = np.array([0, 5_000], dtype=np.int64)
    width = delta_shelf_width(mesh, mouths, np.array([4e8, 2e6]))
    big, small = width[mouths]
    assert 250e3 < big <= 350e3 and 10e3 < small < 40e3
    distance = np.arccos(np.clip(mesh.xyz @ mesh.xyz[mouths].T, -1, 1)) * RADIUS
    assert np.all(width[np.all(distance > 800e3, axis=1)] == 0)


# The digest pins the sea floor of the small FAST build on the synthetic world: the
# elevation of every water node (display bathymetry with seamounts) in whole
# millimetres, so a last-bit difference between platforms does not move it. Update
# it on purpose when the sea floor is meant to change, never to make a refactor pass.
# Relief v62: 17 of the build's 54 enclosed basins are drawn shallow (137 sea nodes).
# Relief v63: ridge-born plateaus replace the plateau outlines (7 provinces, 7 halves,
# no conjugate, 106 sea nodes lifted, each half faded towards the other side of its pair).
# Relief v64: one ridge pair for both flanks of a ridge moves every age, segment and
# fracture zone (8 provinces, 9 halves with one conjugate, 141 sea nodes lifted).
# Relief v65: hotspot tracks as the floor's last step (20 tracks: 5 tectonic, 2 on-ridge,
# 13 off-ridge; 9 head plateaus, 264 edifices; 3,253 of 8,384 sea nodes changed).
# Relief v66: continental fragments before the tracks, standing off the coast (14
# fragments, 120 of 8,384 sea nodes lifted). Relief v67: island arcs behind the
# ocean-ocean trenches and past the back-arc basins, under water (16 frontal and 4 remnant
# crest nodes; 423 of 8,384 sea nodes lifted, by up to 3.7 km). Relief v68: the depth for
# age and the long wave refitted to Earth on the plate frame's ages (7,691 of 8,384 sea
# nodes changed, 2,169 of them deeper; median 122 m, up to 888 m). Relief v69: the sea
# code is unchanged, but collision highlands and the swell's share changed the land, so
# rivers bring 14 % more sediment through 438 mouths, not 427 (7,025 of 8,384 sea nodes
# changed, median 412 m, up to 4.45 km; with v68's sediment the floor is v68's). Its
# review's fixes (the highland's side, partial targets) moved the land again: 442 mouths,
# 1.8 % more sediment, 6,717 sea nodes changed (median 458 m, up to 4.33 km); with the
# earlier sediment the floor is the earlier one. Relief v71 (ADR-0196): the volcanoes at
# sea are unchanged, but those on land are smaller, so their feet reach the sea floor
# less and rivers bring 0.1 % more sediment (227 of 8,384 sea nodes changed, median 0.2 m,
# up to 1.26 km); without the land volcanoes and with the earlier sediment the floor is
# the earlier one.
# Relief v73: each seamount drawn from the seed and its own place (6,645 of 8,384 sea
# nodes changed, median 451 m, up to 4.35 km).
SEA_FLOOR_SHA256 = "46f2f09526ef5b7d6acc1ea91fba168ef18e364ef6118545f6265a549e75058a"


def test_sea_floor_of_a_small_build_is_pinned(world_path: Path) -> None:
    result = generate_planet(open_world(world_path), FAST)
    millimetres = np.round(result.elevation_m[~result.land] * 1000).astype("<i8")
    assert hashlib.sha256(millimetres.tobytes()).hexdigest() == SEA_FLOOR_SHA256


# The digest pins every node's elevation, in whole millimetres, of the small FAST build
# of the landform example world and recipe. Geology recipe version 3 changed the file
# (ADR-0181) and was checked to build these exact bytes from the converted recipe, so
# it moves only when the planet is meant to change. Relief v63: ridge-born plateaus
# replace the plateau outlines (one province, one half, no conjugate, 434 sea nodes
# lifted, faded towards the other side of its pair). Relief v64: one ridge pair for both
# flanks of a ridge moves the sea floor's ages and segments (two provinces, two halves, no
# conjugate, 888 sea nodes lifted). Relief v65: hotspot tracks as the sea floor's last
# step (9 tracks: 6 tectonic, 3 off-ridge; 6 head plateaus, 21 edifices; 8,137 of 11,145
# sea nodes changed, most by the swells). Relief v66: continental fragments before the
# tracks, standing off the coast (one fragment placed of two, the other found no place;
# 47 of 11,145 sea nodes lifted). Relief v67: island arcs behind the ocean-ocean trenches,
# under water (3 frontal crest nodes, no remnant arc; 1,128 of 11,145 sea nodes lifted, by
# up to 1.7 km). Relief v68: the depth for age and the long wave refitted to Earth on the
# plate frame's ages (10,709 of 11,145 sea nodes changed, 2,949 of them deeper; median
# 137 m, up to 876 m). Relief v69: no collision highland and the same land; two sea
# nodes moved by under 0.05 m. Relief v71: Earth's sizes and places for the volcanoes on
# land (152 of 855 land nodes changed, by up to 791 m; one sea node by 1.5 m).
# Relief v73: each seamount drawn from the seed and its own place (6,578 of 11,145 sea
# nodes changed, median 336 m, up to 5.1 km; the same land).
LANDFORM_EXAMPLE_SHA256 = "9fadc8fe49155531813d18e8e52da2bb995c6fb63e1988cd1719c2565729eeaa"


def test_the_landform_example_builds_a_pinned_planet() -> None:
    examples = ROOT / "examples/world"
    recipe = read_geology(examples / "landform-world.geology.json")[0]
    result = generate_planet(open_world(examples / "landform-world.world.json"), FAST, recipe)
    millimetres = np.round(result.elevation_m * 1000).astype("<i8")
    assert hashlib.sha256(millimetres.tobytes()).hexdigest() == LANDFORM_EXAMPLE_SHA256


def test_pit_catchments_are_found_from_receivers() -> None:
    from map_maker.terrain.pipeline.planet_kernels import draining_to

    # 0 <- 1 <- 2 (pit chain), 3 -> 4 -> sea (5)
    receiver = np.array([-1, 0, 1, 4, 5, -1], dtype=np.int64)
    water = np.array([False, False, False, False, False, True])
    trapped = draining_to(receiver, water, np.array([0], dtype=np.int64))
    assert trapped.tolist() == [True, True, True, False, False, False]


def test_volcanoes_follow_tectonic_settings_and_stay_below_sea_level_offshore() -> None:
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics
    from map_maker.terrain.pipeline.planet_volcanism import (
        ARC,
        CALDERA,
        GUYOT_DEPTH_M,
        SEAMOUNT,
        Volcanoes,
        edifice_height,
        place_volcanoes,
    )

    mesh = build_mesh(40_000, RADIUS, 9)
    land = mesh.xyz[:, 0] > 0.2
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 5)
    ground = np.where(land, 500.0, -4000.0)
    first = place_volcanoes(mesh, land, coast, plates, 21, ground)
    second = place_volcanoes(mesh, land, coast, plates, 21, ground)
    assert len(first) > 0 and np.array_equal(first.xyz, second.xyz)
    nearest = np.argmax(first.xyz @ mesh.xyz.T, axis=1)
    arc = first.setting == ARC
    # Arc volcanoes stand inland on leading-edge coasts.
    assert np.all(land[nearest[arc]]) and np.all(plates.leading[nearest[arc]] > 0.4)
    assert np.all(first.height_m[first.kind != SEAMOUNT] <= 6600 * 1.05)
    # A lone caldera has a floor below its rim.
    one = Volcanoes(
        np.array([[1.0, 0.0, 0.0]]), np.array([2000.0]), np.array([20e3]),
        np.array([CALDERA]), np.array([ARC]), np.array([True]), np.array([0.0]),
        np.array([6e3]), np.array([500.0]), np.array([np.nan]), np.array([False]),
    )
    angles = np.array([0.0, 5.5e3, 30e3]) / RADIUS
    points = np.stack([np.cos(angles), np.sin(angles), np.zeros(3)], axis=1)
    centre, rim, outside = edifice_height(points, RADIUS, one)
    assert centre < rim and outside == 0.0
    assert GUYOT_DEPTH_M < 0


def test_land_volcanoes_have_earths_sizes_and_stand_on_high_ground() -> None:
    from scipy.spatial import KDTree

    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_noise import fbm3
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics
    from map_maker.terrain.pipeline.planet_volcanism import (
        HOTSPOT,
        SETTLE_M,
        STRATO,
        place_volcanoes,
    )

    radius = 2.5e6  # small, so that the mesh resolves the reach of the move
    mesh = build_mesh(250_000, radius, 9)
    land = mesh.xyz[:, 0] > -0.3
    coast = coast_distance(mesh, land)
    hills = np.where(land, 1500 + 1400 * fbm3(mesh.xyz, 3, 4, radius / 60e3), -4000.0)
    placed = [
        place_volcanoes(
            mesh, land, coast, plate_tectonics(mesh, land, coast, seed), seed, hills, True
        )
        for seed in range(12)
    ]
    tree = KDTree(mesh.xyz)
    heights, ranks = [], []
    for volcanoes in placed:
        node = np.asarray(tree.query(volcanoes.xyz)[1])
        ashore = land[node]
        for k in np.flatnonzero(ashore):
            near = np.asarray(tree.query_ball_point(volcanoes.xyz[k], SETTLE_M / radius))
            ranks.append(float(np.mean(hills[near] <= hills[node[k]])))
        heights.extend(volcanoes.height_m[ashore & (volcanoes.kind == STRATO)])
        # Old ones of a plume's track leave no hill.
        track = ashore & (volcanoes.setting == HOTSPOT)
        assert np.all(volcanoes.age_myr[track] < 15)
    # Earth's composite volcanoes rise 1.02 km in the median, the highest 3.1 km.
    assert len(heights) > 100 and max(heights) <= 3100
    assert np.median(heights) == pytest.approx(1020, rel=0.2)
    assert np.mean(ranks) > 0.75  # half of the ground near a random place is lower


def test_high_volcanoes_stand_in_rough_country_and_small_cones_on_plains() -> None:
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_noise import fbm3
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics
    from map_maker.terrain.pipeline.planet_volcanism import place_volcanoes

    mesh = build_mesh(40_000, RADIUS, 9)
    land = mesh.xyz[:, 0] > 0.2
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 5)
    rough = 300 + 400 * fbm3(mesh.xyz, 3, 3, RADIUS / 500e3)

    def highest(relief: float) -> float:
        ground = np.where(land, 1000 + relief * rough, -4000.0)
        volcanoes = place_volcanoes(mesh, land, coast, plates, 21, ground)
        ashore = land[np.argmax(volcanoes.xyz @ mesh.xyz.T, axis=1)]
        return float(volcanoes.height_m[ashore].max())

    assert highest(0.0) <= 150 < highest(0.2) < highest(3.0) <= 3100


def test_the_relief_moves_no_volcano_at_sea() -> None:
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics
    from map_maker.terrain.pipeline.planet_volcanism import place_volcanoes

    mesh = build_mesh(40_000, RADIUS, 9)
    land = mesh.xyz[:, 0] > 0.2
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 5)
    grounds = (np.where(land, 500.0, -4000.0), np.where(land, 3000 * mesh.xyz[:, 0], -4000.0))
    flat, steep = (place_volcanoes(mesh, land, coast, plates, 21, g, True) for g in grounds)
    at_sea = ~land[np.argmax(flat.xyz @ mesh.xyz.T, axis=1)]
    assert at_sea.sum() > 50
    for name in ("xyz", "height_m", "radius_m", "summit_m"):
        before, after = getattr(flat, name)[at_sea], getattr(steep, name)[at_sea]
        assert np.array_equal(before, after, equal_nan=True)


def test_land_volcanoes_are_long_and_cut_by_valleys_but_not_on_the_mesh() -> None:
    from map_maker.terrain.pipeline.planet_volcanism import (
        RIFT,
        SHIELD,
        STRATO,
        Volcanoes,
        edifice_height,
    )

    def surface(kind: int, radius: float, widened: float) -> tuple[np.ndarray, np.ndarray]:
        one = Volcanoes(
            np.array([[1.0, 0.0, 0.0]]), np.array([2000.0]), np.array([radius]),
            np.array([kind]), np.array([RIFT]), np.array([False]), np.array([1.0]),
            np.array([0.0]), np.array([0.0]), np.array([np.nan]), np.array([False]),
        )
        axis = np.arange(-2.0, 2.0, 0.02) * max(radius, widened) / RADIUS
        y, z = (a.ravel() for a in np.meshgrid(axis, axis))
        points = np.stack([np.sqrt(1 - y**2 - z**2), y, z], axis=1)
        height = edifice_height(points, RADIUS, one, widened).reshape(len(axis), len(axis))
        return height, np.stack([y, z], axis=1)

    for kind, radius in ((STRATO, 8e3), (SHIELD, 25e3)):
        height, place = surface(kind, radius, 0.0)
        assert height.min() == 0.0 and 1900 < height.max() <= 2000
        # The upper part is longer than wide, as Earth's are by 1.7 on average.
        spread = np.linalg.eigvalsh(np.cov(place[height.ravel() > 600].T))
        assert 1.3 < np.sqrt(spread[1] / spread[0]) < 2.2
        # Going round its flank one crosses ridges and valleys, which a mesh that widens
        # cones does not carry.
        theta = np.linspace(0, 2 * np.pi, 361)
        ring = np.round(100 + 30 * np.stack([np.cos(theta), np.sin(theta)])).astype(int)
        cut, smooth = (
            surface(kind, radius, widened)[0][ring[0], ring[1]] for widened in (0.0, radius)
        )
        depth = smooth - cut
        assert np.all(depth >= -1e-6) and depth.max() > 80
        deep = depth > 40
        assert 5 <= np.sum(deep[1:] & ~deep[:-1]) <= 20


def test_flood_basalts_cover_land_at_the_old_end_of_a_hotspot_track() -> None:
    from map_maker.terrain.pipeline.planet_forcing import TRAP_RADIUS_M, flood_basalts
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

    mesh = build_mesh(20_000, RADIUS, 10)
    land = np.ones(mesh.size, dtype=bool)
    land[np.argmin(mesh.xyz[:, 2])] = False  # one ocean node so coasts exist
    from map_maker.terrain.pipeline.planet_forcing import coast_distance

    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 3)
    cover = flood_basalts(mesh, land, coast, plates)
    assert np.all((cover >= 0) & (cover <= 1))
    # Each province is at most a few times the nominal radius across.
    assert mesh.area_m2[cover > 0.5].sum() < len(plates.plumes) * np.pi * (1.5 * TRAP_RADIUS_M) ** 2


def test_flood_basalts_are_hard_rock_stripped_from_fast_rising_ground(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from map_maker.terrain.pipeline import planet_forcing as pf

    mesh = build_mesh(20_000, RADIUS, 5)
    land = mesh.xyz[:, 2] > -0.2
    coast = coast_distance(mesh, land)
    for name in ("CRATON_UPLIFT", "SWELL_UPLIFT", "HILL_UPLIFT"):
        monkeypatch.setattr(pf, name, 0.0)
    forcing = pf.procedural_forcing(mesh, land, coast, 11, 12)
    ranges = forcing.uplift
    monkeypatch.setattr(pf, "TRAP_STRIP_UPLIFT", (1.0, 2.0))
    laid = pf.procedural_forcing(mesh, land, coast, 11, 12).flood_basalt
    fast, slow = ranges >= 1e-4, ranges <= 3e-5
    assert (laid[fast] > 0.5).sum() > 5 and (laid[slow] > 0.5).sum() > 5
    # Ranges rising fast exhume the lava pile within the run; slower ground keeps it.
    assert not forcing.flood_basalt[fast].any()
    np.testing.assert_array_equal(forcing.flood_basalt[slow], laid[slow])
    # The pile is hard rock that does not rise on its own.
    def no_traps(on: SphereMesh, *_: object) -> np.ndarray:
        return np.zeros(on.size)

    monkeypatch.setattr(pf, "flood_basalts", no_traps)
    bare = pf.procedural_forcing(mesh, land, coast, 11, 12)
    np.testing.assert_array_equal(bare.uplift, ranges)
    np.testing.assert_allclose(
        forcing.texture / bare.texture, 1 - (1 - pf.TRAP_ERODIBILITY) * forcing.flood_basalt
    )


def test_mountain_belts_bend_and_widen_along_strike_at_one_height() -> None:
    from map_maker.terrain.pipeline.planet_forcing import orogen_profile, strike_variation
    from map_maker.terrain.pipeline.planet_mesh import build_mesh

    mesh = build_mesh(40_000, RADIUS, 12)
    p = mesh.xyz
    # A straight belt along the equator, 100 km half-width.
    across_m = p[:, 2] * RADIUS
    half_width = np.full(mesh.size, 100e3)
    side = np.ones(mesh.size)
    across, half = strike_variation(p, 5, across_m, half_width, side)
    assert np.all(np.abs(across - across_m) <= 1.7 * half_width + 1)
    assert np.std(across - across_m) > 0.2 * 100e3
    # The bend goes to one side of the boundary: none is left where no side counts.
    np.testing.assert_array_equal(
        strike_variation(p, 5, across_m, half_width, np.zeros(mesh.size))[0], across_m
    )
    assert np.all((half >= 0.6 * half_width - 1) & (half <= 1.4 * half_width + 1))
    assert np.ptp(half) > 0.5 * 100e3
    # The main axis runs at one height wherever the belt stands: no saddles or gaps
    # break it into pieces (the erosion still raises massifs and cuts passes).
    crest = orogen_profile(across, half, p, 5, side)
    heights = crest[np.abs(across) < 0.2 * half]
    assert len(heights) > 100
    np.testing.assert_allclose(heights, 1.0)


def test_fold_belts_are_en_echelon_anticlines_not_rails() -> None:
    from scipy.ndimage import find_objects, label

    from map_maker.terrain.pipeline.planet_forcing import FOLD_MEAN, fold_train

    # A straight fold belt along the equator, sampled every 3 km for 3,000 km.
    step = 3e3
    along, across = np.meshgrid(np.arange(0, 3000e3, step), np.arange(-150e3, 150e3, step))
    lon, lat = along / RADIUS, across / RADIUS
    p = np.stack(
        (np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)), axis=-1
    ).reshape(-1, 3)
    folds = fold_train(p, across.ravel(), 7, 12e3).reshape(across.shape)
    # The belt keeps the uplift of even folds...
    assert abs(folds.mean() - FOLD_MEAN) < 0.06
    # ...but its anticlines are not rails along the whole belt: they wander, step
    # sideways and plunge out, so each is a few hundred kilometres long.
    assert folds.std(axis=1).mean() > 0.2
    labels = np.zeros(folds.shape, dtype=np.int32)
    label(folds > 0.6, output=labels)
    count = int(labels.max())
    lengths = [(s[1].stop - s[1].start) * step for s in find_objects(labels)]
    assert count > 30 and max(lengths) < 1500e3 and np.median(lengths) < 400e3
    # A mesh too coarse for the wavelength gets the belt's mean, not aliased folds.
    assert np.allclose(fold_train(p, across.ravel(), 7, 30e3), FOLD_MEAN)


def test_koppen_classes_follow_the_standard_rules() -> None:
    from map_maker.terrain.pipeline.planet_koppen import KOPPEN, classify_koppen

    def one(mean: float, warm: float, cold: float, p_warm: float, p_cold: float) -> str:
        def a(v: float) -> np.ndarray:
            return np.array([v])

        classes = classify_koppen(a(mean), a(warm), a(cold), a(p_warm), a(p_cold), np.array([True]))
        return KOPPEN[int(classes[0])]

    assert one(26, 28, 24, 2600, 2400) == "Af"  # rainforest
    assert one(27, 32, 20, 2200, 100) == "Aw"  # savanna, dry winter
    assert one(24, 34, 12, 60, 40) == "BWh"  # hot desert
    assert one(16, 24, 9, 60, 1100) == "Csa"  # Mediterranean, dry summer
    assert one(9, 17, 2, 900, 800) == "Cfb"  # oceanic
    assert one(-4, 16, -24, 700, 300) == "Dfc"  # boreal
    assert one(-12, 4, -28, 300, 200) == "ET"  # tundra
    assert one(-30, -8, -45, 100, 100) == "EF"  # ice cap


def test_air_is_more_continental_downwind_of_land() -> None:
    from map_maker.terrain.domain.planet import PlanetClimateSettings
    from map_maker.terrain.pipeline.planet_climate import simulate_climate
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh

    mesh = build_mesh(20_000, RADIUS, 11)
    lon = np.degrees(np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0]))
    lat = np.degrees(np.arcsin(mesh.xyz[:, 2]))
    # A mid-latitude continent under the westerlies.
    land = (np.abs(lon) < 40) & (lat > 35) & (lat < 60)
    coast = coast_distance(mesh, land)
    climate = simulate_climate(
        mesh, np.where(land, 200.0, 0.0), land, coast, PlanetClimateSettings(), steps=200
    )
    near_coast = land & (coast < 400e3) & (lat > 42) & (lat < 53)
    west = near_coast & (lon < -25)
    east = near_coast & (lon > 25)
    assert climate.continentality[east].mean() > climate.continentality[west].mean()
    span = climate.warm_c - climate.cold_c
    assert span[east].mean() > span[west].mean()


def test_surface_wind_crosses_the_isobars_towards_low_pressure() -> None:
    from map_maker.terrain.pipeline.planet_circulation import (
        FRICTION_PER_S,
        OMEGA,
        frictional_winds,
    )

    lat = np.deg2rad(np.array([0.0, 30.0, -30.0]))
    # Pressure rises eastwards by 1 hPa per 100 km, so the low lies to the west.
    gradient = np.full(3, 1e-5)
    u, v = frictional_winds(lat, gradient, np.zeros(3))
    assert np.all(u < 0)
    # At the equator the wind blows straight down the gradient. Elsewhere the
    # Coriolis force turns it, keeping the low on its left in the north and on its
    # right in the south, by the ratio of the Coriolis parameter to friction.
    assert v[0] == pytest.approx(0.0, abs=1e-12)
    assert v[1] > 0 > v[2]
    assert v[1] / -u[1] == pytest.approx(2 * OMEGA * np.sin(lat[1]) / FRICTION_PER_S)
    _, retrograde = frictional_winds(lat, gradient, np.zeros(3), prograde=False)
    assert retrograde[1] < 0 < retrograde[2]


def test_heat_lows_rise_only_where_the_monsoon_feeds_them() -> None:
    from map_maker.terrain.pipeline.planet_circulation import MONSOON_INFLOW_M_S, ascent_pressure

    lat = np.deg2rad(np.array([25.0, 25.0, -25.0, 25.0, 3.0]))
    belts = np.full(5, 4.0)  # under the subtropical high
    low = belts - 6.0  # a heat low 6 hPa deep
    inflow = MONSOON_INFLOW_M_S
    east = np.array([inflow, 0.0, 0.0, -5.0, -5.0])
    north = np.array([0.0, inflow, -inflow, -2.0, -2.0])
    rising = ascent_pressure(lat, low, belts, east, north)
    # Westerly or poleward inflow, in either hemisphere, makes it rising air.
    np.testing.assert_allclose(rising[:3], -2.0)
    # Under easterly, equatorward trades the air above it still sinks.
    assert rising[3] == pytest.approx(4.0)
    # In the deep tropics the trough rises whatever its inflow.
    assert rising[4] == pytest.approx(-2.0)
    # Cold highs count in full.
    np.testing.assert_allclose(ascent_pressure(lat, belts + 3, belts, east, north), 7.0)


def test_poleward_flow_rises_and_equatorward_flow_sinks_in_the_subtropics() -> None:
    from map_maker.terrain.pipeline.planet_circulation import (
        POLEWARD_ASCENT_HPA_PER_M_S,
        poleward_ascent,
    )

    # Pairs of nodes at one latitude, each flowing 2 m/s poleward or equatorward of
    # the mean meridional wind of its latitude.
    lat = np.deg2rad(np.array([25.0, 25.0, -25.0, -25.0, 3.0, 3.0, 60.0, 60.0]))
    north = np.array([3.0, -1.0, -3.0, 1.0, 3.0, -1.0, 3.0, -1.0])
    rising = poleward_ascent(lat, north)
    step = 2 * POLEWARD_ASCENT_HPA_PER_M_S
    # In the subtropics of either hemisphere poleward air rises and equatorward air sinks ...
    np.testing.assert_allclose(rising[:4], [-step, step, -step, step])
    # ... but not in the deep tropics or poleward of the subtropical highs.
    np.testing.assert_allclose(rising[4:], 0.0)
    # A wind that is the same along a latitude neither lifts nor sinks the air.
    np.testing.assert_allclose(poleward_ascent(lat, np.full(8, 4.0)), 0.0)


def test_poleward_summer_wind_wets_a_subtropical_east_coast(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from map_maker.terrain.pipeline import planet_circulation

    mesh = build_mesh(20_000, RADIUS, 12)
    lon, lat = np.rad2deg(mesh.lon), np.rad2deg(mesh.lat)
    land = (np.abs(lon) < 50) & (lat > 5) & (lat < 40)
    elevation = np.where(land, 200.0, 0.0)
    coast = coast_distance(mesh, land)
    s = PlanetClimateSettings()
    band = land & (lat > 20) & (lat < 35) & (coast < 600e3)
    east, west = band & (lon > 35), band & (lon < -35)
    climate = simulate_climate(mesh, elevation, land, coast, s, steps=200)
    monkeypatch.setattr(planet_circulation, "POLEWARD_ASCENT_HPA_PER_M_S", 0.0)
    plain = simulate_climate(mesh, elevation, land, coast, s, steps=200)
    # On the western flank of the ocean's subtropical high the summer wind blows
    # further poleward than on the west coast, under the eastern flank of the other.
    v = climate.season_wind_north[1]
    assert v[east].mean() > v[west].mean() + 2
    # So the east coast's air rises and its summer rain grows by over a third,
    # while the west coast's hardly changes.
    warm, plain_warm = climate.precip_warm_mm, plain.precip_warm_mm
    assert warm[east].mean() > 1.33 * plain_warm[east].mean()
    assert warm[west].mean() == pytest.approx(plain_warm[west].mean(), rel=0.1)


def test_a_subtropical_continent_has_a_monsoon_coast_and_a_desert_interior() -> None:
    from map_maker.terrain.pipeline.planet_climate import season_winds, temperatures

    mesh = build_mesh(20_000, RADIUS, 12)
    lon, lat = np.rad2deg(mesh.lon), np.rad2deg(mesh.lat)
    land = (np.abs(lon) < 50) & (lat > 5) & (lat < 40)
    elevation = np.where(land, 200.0, 0.0)
    coast = coast_distance(mesh, land)
    s = PlanetClimateSettings()
    climate = simulate_climate(mesh, elevation, land, coast, s, steps=200)
    temperature = temperatures(mesh, elevation, land, coast, s, climate.continentality)
    _, ascent = season_winds(mesh, land, elevation, temperature, s)
    v, rising = climate.season_wind_north[1], ascent[1]  # northern summer
    south = land & (lat > 5) & (lat < 15)
    interior = land & (lat > 25) & (lat < 35)
    # The summer heat low draws in poleward monsoon air, which rises and rains ...
    assert v[south].mean() > 0 > rising[south].mean()
    # ... while the interior keeps equatorward trades under sinking air: a desert.
    assert v[interior].mean() < 0 < rising[interior].mean()
    warm = climate.precip_warm_mm
    assert warm[south].mean() > 10 * warm[interior].mean()
    assert np.median(climate.precipitation_mm[interior]) < 250


def test_a_winter_continental_high_weakens_snowfall_without_stopping_it() -> None:
    from map_maker.terrain.pipeline.planet_climate import season_winds, temperatures

    mesh = build_mesh(20_000, RADIUS, 12)
    lon, lat = np.rad2deg(mesh.lon), np.rad2deg(mesh.lat)
    land = (np.abs(lon) < 60) & (lat > 40) & (lat < 70)
    elevation = np.where(land, 200.0, 0.0)
    coast = coast_distance(mesh, land)
    s = PlanetClimateSettings()
    climate = simulate_climate(mesh, elevation, land, coast, s, steps=200)
    temperature = temperatures(mesh, elevation, land, coast, s, climate.continentality)
    _, ascent = season_winds(mesh, land, elevation, temperature, s)
    interior = land & (coast > 1000e3)
    west = land & (coast < 300e3) & (lon < 0)
    # The cold interior builds a strong winter high (southern summer is northern winter) ...
    assert ascent[0][interior].mean() > 10
    # ... which dries its winters, but storms still bring snow, as in western Siberia.
    cold = climate.precip_cold_mm
    assert 0.15 * cold[west].mean() < cold[interior].mean() < 0.6 * cold[west].mean()
    assert cold[interior].min() > 0.05 * cold[west].mean()


def test_snowline_rises_with_dryness_and_massifs_warm_in_summer() -> None:
    from map_maker.terrain.pipeline.planet_climate import mass_elevation_warming
    from map_maker.terrain.pipeline.planet_ice import equilibrium_line_c
    from map_maker.terrain.pipeline.planet_mesh import build_mesh

    ela = equilibrium_line_c(np.array([100.0, 1000.0, 2000.0]))
    assert ela[0] < ela[1] < ela[2]
    assert -2.5 < ela[0] < -1.5 and 0.5 < ela[1] < 1.5 and 3.5 < ela[2] < 4.5
    mesh = build_mesh(20_000, RADIUS, 13)
    plateau = np.where(mesh.xyz[:, 2] > 0.8, 4500.0, 200.0)
    warming = mass_elevation_warming(mesh, plateau)
    assert warming[mesh.xyz[:, 2] > 0.95].mean() > 3.0
    assert np.all(warming[mesh.xyz[:, 2] < 0.0] == 0.0)


def test_planned_islands_emerge_while_other_seamounts_stay_drowned() -> None:
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_volcanism import (
        GUYOT_DEPTH_M,
        HOTSPOT,
        INTRAPLATE,
        SEAMOUNT,
        Volcanoes,
        emerge,
        sea_floor_with_volcanoes,
    )

    mesh = build_mesh(20_000, RADIUS, 14)
    water = np.ones(mesh.size, dtype=bool)
    floor = np.full(mesh.size, -4500.0)
    a = mesh.xyz[100]
    b = mesh.xyz[int(np.argmin(mesh.xyz @ a))]  # the far side of the planet
    volcanoes = Volcanoes(
        np.stack((a, b)), np.array([3000.0, 3000.0]), np.array([25e3, 25e3]),
        np.array([SEAMOUNT, SEAMOUNT]), np.array([HOTSPOT, INTRAPLATE]),
        np.array([True, False]), np.array([0.0, 50.0]), np.zeros(2), np.zeros(2),
        np.array([3500.0, np.nan]), np.array([False, False]),
    )
    risen = emerge(volcanoes, mesh, water, floor)
    assert risen.emergent.tolist() == [True, False]
    assert risen.height_m[0] == pytest.approx(8000.0)
    surface = sea_floor_with_volcanoes(np.stack((a, b)), RADIUS, risen, np.full(2, -4500.0))
    assert surface[0] == pytest.approx(3500.0, rel=0.02)
    assert surface[1] <= GUYOT_DEPTH_M


def test_placed_wonder_settings_fix_what_they_name() -> None:
    from scipy.spatial import KDTree

    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_scarps import authored_tepuis, tepui_height_m
    from map_maker.terrain.pipeline.planet_volcanism import placed_volcano
    from map_maker.terrain.pipeline.planet_wonders import authored_craters, chasm_with_canyons
    from map_maker.terrain.pipeline.wonder_geometry import destination

    mesh = build_mesh(20_000, RADIUS, 13)
    land = np.ones(mesh.size, dtype=bool)
    ground = np.full(mesh.size, 2000.0)
    site = np.array([1.0, 0.0, 0.0])
    # A fixed height replaces the one from the size; the rest of the shape stays.
    for kind, radius, height in (
        ("titan", 280e3, 12000.0), ("shattered", 35e3, 3000.0), ("active", 60e3, 8000.0)
    ):
        free = placed_volcano(kind, site, radius, 7)
        fixed = placed_volcano(kind, site, radius, 7, height)
        assert fixed.height_m[0] == height != free.height_m[0]
        assert fixed.radius_m[0] == free.radius_m[0]
    # Tepuis: values left blank are drawn as they would be without the others.

    def tepui(fixed: tuple[float | None, float | None, float | None] | None) -> Tepuis:
        return authored_tepuis(
            mesh, land, site[None], np.array([30e3]), ("T",), (np.random.default_rng(3),),
            None if fixed is None else (fixed,),
        )

    free_tepui, fixed_tepui = tepui(None), tepui((2500.0, 1.5, 60.0))
    assert free_tepui.height_m[0] == tepui_height_m(30e3)
    assert (fixed_tepui.height_m[0], fixed_tepui.aspect[0]) == (2500.0, 1.5)
    assert fixed_tepui.azimuth[0] == pytest.approx(np.radians(60.0))
    assert tepui((None, 1.5, None)).azimuth[0] == free_tepui.azimuth[0]
    # Craters: a fixed depth, or an error where the ground cannot hold it.
    craters = authored_craters(
        mesh, land, ground, site[None], np.array([100e3]), ("The Eye",), (1500.0,)
    )
    assert craters.depth_m[0] == 1500.0
    with pytest.raises(ValueError, match="The Eye: the ground there holds a crater at most"):
        authored_craters(mesh, land, ground, site[None], np.array([100e3]), ("The Eye",), (5e3,))
    # Chasms: counts of side canyons and troughs, and a cap on the depth.
    tree = KDTree(mesh.xyz)
    end = destination(site, 0.5, 800e3 / RADIUS)

    def chasm(depth: float = 3000.0, **counts: float) -> Chasms:
        return chasm_with_canyons(
            site, end, 40e3, depth, ground, tree, RADIUS, np.random.default_rng(5), **counts
        )

    bare, rich, free_chasm = chasm(side_canyons=0, parallel_troughs=0), chasm(
        side_canyons=8, parallel_troughs=3
    ), chasm()
    assert len(bare) <= 1 + 4 < len(rich)  # only the splays at its two ends remain
    assert np.array_equal(bare.paths[0], free_chasm.paths[0])
    assert np.array_equal(rich.paths[0], free_chasm.paths[0])
    shallow = chasm(800.0)
    assert shallow.depth_m[0].max() <= 800.0 < free_chasm.depth_m[0].max()


def test_titan_is_a_giant_inland_shield_with_a_basal_cliff() -> None:
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics
    from map_maker.terrain.pipeline.planet_volcanism import (
        MAX_SUMMIT_M,
        TITAN,
        TITAN_MIN_COAST_M,
        edifice_height,
        place_volcanoes,
        wonder_volcanoes,
    )

    mesh = build_mesh(20_000, RADIUS, 13)
    land = mesh.xyz[:, 2] > -0.2
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 4)
    ground = np.where(land, 300.0, -4000.0)
    plain = place_volcanoes(mesh, land, coast, plates, 4, ground)
    assert not (plain.setting == TITAN).any()
    volcanoes = wonder_volcanoes(mesh, land, coast, 4, ("titan",))
    titan = volcanoes.subset(volcanoes.setting == TITAN)
    assert len(titan) == 1 and titan.height_m[0] > MAX_SUMMIT_M
    site = int(np.argmax(mesh.xyz @ titan.xyz[0]))
    assert land[site] and coast[site] >= TITAN_MIN_COAST_M
    # Radial profiles: the caldera floor sits below its rim, and the flank
    # ends in a cliff much steeper than the shield's slopes.
    east = np.cross([0.0, 0.0, 1.0], titan.xyz[0])
    east /= np.linalg.norm(east)
    north = np.cross(titan.xyz[0], east)
    azimuth = np.linspace(0, 2 * np.pi, 72, endpoint=False)
    radius = float(titan.radius_m[0])
    distance = np.arange(0.0, 1.5 * radius, 2e3)
    tangent = np.cos(azimuth)[:, None] * east + np.sin(azimuth)[:, None] * north
    angle = (distance / RADIUS)[None, :, None]
    points = (np.cos(angle) * titan.xyz[0] + np.sin(angle) * tangent[:, None, :]).reshape(-1, 3)
    height = edifice_height(points, RADIUS, titan).reshape(len(azimuth), len(distance))
    assert np.median(height[:, 0]) < np.median(height[:, 20])  # caldera floor below rim
    drop = -np.diff(height, axis=1) / 2e3
    mid = (distance[1:] > 0.3 * radius) & (distance[1:] < 0.6 * radius)
    flank = np.median(drop[:, mid])
    cliff = np.median(drop.max(axis=1))
    assert cliff > 3 * flank


def test_craters_have_level_troughs_central_plateaus_and_raised_rims() -> None:
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_wonders import (
        crater_relief,
        level_crater_floors,
        place_craters,
    )

    mesh = build_mesh(60_000, RADIUS, 14)
    land = mesh.xyz[:, 2] > -0.3
    coast = coast_distance(mesh, land)
    # Land sloping by ~2 km across a hemisphere.
    ground = np.where(land, 1500.0 + 1000.0 * mesh.xyz[:, 0], 0.0)
    craters = place_craters(mesh, land, coast, ground, np.random.default_rng(3))
    assert len(craters) >= 1
    for xyz, radius in zip(craters.xyz, craters.radius_m, strict=True):
        site = int(np.argmax(mesh.xyz @ xyz))
        assert land[site] and coast[site] > 2 * radius
    xyz, radius, depth = craters.xyz[0], craters.radius_m[0], craters.depth_m[0]
    s = np.arccos(np.clip(mesh.xyz @ xyz, -1, 1)) * RADIUS / radius
    levelled = level_crater_floors(mesh, ground, craters)
    assert np.ptp(levelled[s < 0.8]) < 1e-6 < np.ptp(ground[s < 0.8])
    east = np.cross([0.0, 0.0, 1.0], xyz)
    east /= np.linalg.norm(east)
    north = np.cross(xyz, east)
    azimuth = np.linspace(0, 2 * np.pi, 360, endpoint=False)
    tangent = np.cos(azimuth)[:, None] * east + np.sin(azimuth)[:, None] * north

    def ring(share: float) -> float:
        angle = share * radius / RADIUS
        points = np.cos(angle) * xyz + np.sin(angle) * tangent
        return float(np.median(crater_relief(points, RADIUS, craters)))

    trough = ring(0.47)
    assert trough < -0.5 * depth
    assert ring(0.0) > trough + 0.6 * depth  # central plateau
    assert ring(1.0) > 0  # raised rim
    assert ring(2.6) == 0


def test_wonders_land_in_the_same_place_at_any_mesh_resolution() -> None:
    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_scarps import place_cliff, tepui_group
    from map_maker.terrain.pipeline.planet_wonders import place_chasm, place_craters

    centres, axes, scarps, mesas = [], [], [], []
    for nodes in (30_000, 120_000):
        mesh = build_mesh(nodes, RADIUS, 15)
        land = mesh.xyz[:, 2] > -0.3
        coast = coast_distance(mesh, land)
        ground = np.where(land, 1500.0 + 1000.0 * mesh.xyz[:, 0], 0.0)
        centres.append(place_craters(mesh, land, coast, ground, np.random.default_rng(5)).xyz)
        axes.append(place_chasm(mesh, land, coast, ground, np.random.default_rng(5)).paths[0])
        scarps.append(place_cliff(mesh, land, coast, ground, np.random.default_rng(5)).paths[0])
        mesas.append(tepui_group(mesh, land, coast, np.random.default_rng(5)).xyz)
    coarse, fine = centres
    assert len(coarse) == len(fine) >= 1
    assert np.allclose(coarse, fine)
    assert np.allclose(*axes)
    assert np.allclose(*scarps)
    assert len(mesas[0]) == len(mesas[1]) >= 1 and np.allclose(*mesas)


def straight_chasm(depth: float) -> tuple[np.ndarray, Chasms]:
    from map_maker.terrain.pipeline.planet_wonders import Chasms
    from map_maker.terrain.pipeline.wonder_geometry import destination, rift_axis

    start = np.array([1.0, 0.0, 0.0])
    end = destination(start, np.pi / 2, 1500e3 / RADIUS)
    axis = rift_axis(start, end, 60e3, RADIUS, np.random.default_rng(4))
    return axis, Chasms((axis,), np.array([60e3]), (np.full(len(axis), depth),))


def test_chasms_have_floors_ragged_walls_shoulders_and_headwalls() -> None:
    from map_maker.terrain.pipeline.planet_wonders import chasm_relief

    axis, chasms = straight_chasm(2000.0)
    assert len(axis) > 100
    # Cross-sections every few vertices along the middle of the chasm, out to
    # seven half widths (30 km) on either side.
    rows = np.arange(len(axis) // 5, 4 * len(axis) // 5, 4)
    tangent = axis[rows + 1] - axis[rows - 1]
    tangent -= np.sum(tangent * axis[rows], axis=1)[:, None] * axis[rows]
    normal = np.cross(axis[rows], tangent / np.linalg.norm(tangent, axis=1)[:, None])
    offsets = np.linspace(-7.0, 7.0, 141)
    angle = (offsets * 30e3 / RADIUS)[None, :, None]
    points = np.cos(angle) * axis[rows][:, None] + np.sin(angle) * normal[:, None]
    height = chasm_relief(points.reshape(-1, 3), RADIUS, chasms).reshape(len(rows), -1)
    centre = height[:, 70]
    assert np.median(centre) == pytest.approx(-2000.0, rel=0.05)  # floor, slightly hummocky
    assert np.all(height[:, [0, -1]] == 0)  # nothing beyond the reach
    assert np.median(height[:, np.abs(offsets - 2.5).argmin()]) > 0.1 * 2000  # shoulders
    # Each wall's rim (where the cut ends) wanders on its own: ragged, and
    # not mirrored by the opposite wall.
    inside = height < -0.1 * 2000
    left = offsets[np.argmax(inside, axis=1)]
    right = offsets[len(offsets) - 1 - np.argmax(inside[:, ::-1], axis=1)]
    assert np.std(right) > 0.1 * np.mean(right) and np.std(left) > 0.1 * np.mean(-left)
    assert abs(np.corrcoef(right, -left)[0, 1]) < 0.6
    # The ends stop at rounded headwalls rather than pinching out.
    ends = chasm_relief(axis[[0, -1]], RADIUS, chasms)
    assert np.all(ends < -0.5 * 2000)
    # A finer map adds detail to the same large shapes.
    fine = chasm_relief(points.reshape(-1, 3), RADIUS, chasms, 500.0).reshape(height.shape)
    assert not np.allclose(fine, height)
    assert np.corrcoef(fine.ravel(), height.ravel())[0, 1] > 0.9


def test_cliffs_raise_a_tilted_block_behind_a_steep_face() -> None:
    from map_maker.terrain.pipeline.planet_scarps import CLIFF_BACK, Cliffs, cliff_relief
    from map_maker.terrain.pipeline.wonder_geometry import destination, rift_axis

    start = np.array([1.0, 0.0, 0.0])
    end = destination(start, np.pi / 2, 600e3 / RADIUS)
    axis = rift_axis(start, end, 30e3, RADIUS, np.random.default_rng(5), wander=0.4)
    height = 2500.0
    cliffs = Cliffs((axis,), np.array([height]), (np.full(len(axis), 200.0),))
    # Cross-sections along the middle third, from 40 km on the low side to
    # 120 km on the high side (left of the path).
    rows = np.arange(len(axis) // 3, 2 * len(axis) // 3, 3)
    tangent = axis[rows + 1] - axis[rows - 1]
    tangent -= np.sum(tangent * axis[rows], axis=1)[:, None] * axis[rows]
    left = np.cross(axis[rows], tangent / np.linalg.norm(tangent, axis=1)[:, None])
    offsets_km = np.arange(-40.0, 120.5, 0.5)
    angle = (offsets_km * 1e3 / RADIUS)[None, :, None]
    points = np.cos(angle) * axis[rows][:, None] + np.sin(angle) * left[:, None]
    h = cliff_relief(points.reshape(-1, 3), RADIUS, cliffs).reshape(len(rows), -1)

    def at(km: float) -> float:
        return float(np.median(h[:, np.abs(offsets_km - km).argmin()]))

    assert at(20.0) > 0.8 * height  # the raised block behind the edge
    back_km = CLIFF_BACK * height / 1e3
    assert 0.2 * height < at(0.5 * back_km) < 0.8 * height  # tilting back
    assert abs(at(-30.0)) < 0.05 * height  # the plain below
    # A steep face: each section climbs most of the height within a few km.
    steepest = np.max(np.diff(h, axis=1), axis=1) / 500.0
    assert np.median(steepest) > 0.3
    # The scarp dies out at its ends.
    ends = cliff_relief(
        np.stack([np.cos(10e3 / RADIUS) * axis[k] + np.sin(10e3 / RADIUS) * left[0]
                  for k in (0, -1)]), RADIUS, cliffs,
    )
    assert np.all(ends < 0.3 * height)


def test_tepuis_stand_flat_topped_behind_sheer_walls() -> None:
    from map_maker.terrain.pipeline.planet_scarps import Tepuis, tepui_relief

    centre = np.array([1.0, 0.0, 0.0])
    tepuis = Tepuis(centre[None], np.array([30e3]), np.array([1800.0]), np.ones(1), np.zeros(1))
    side = np.linspace(-90e3, 90e3, 181) / RADIUS
    y, z = np.meshgrid(side, side)
    points = np.stack([np.ones(y.size), y.ravel(), z.ravel()], axis=1)
    points /= np.linalg.norm(points, axis=1)[:, None]
    h = tepui_relief(points, RADIUS, tepuis)
    assert h[np.argmax(points @ centre)] == pytest.approx(1800.0, rel=0.1)
    top = h > 0.8 * 1800.0
    walls = (h > 0.25 * 1800.0) & ~top
    assert top.sum() > 2000  # a broad summit (km^2 on this 1 km grid)
    assert walls.sum() < 0.15 * top.sum()  # with sheer sides
    assert np.all(h[points @ centre < np.cos(80e3 / RADIUS)] == 0)


def test_random_cliffs_and_tepuis_stand_inland() -> None:
    from scipy.spatial import KDTree

    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_scarps import (
        CLIFF_BACK,
        CLIFF_COAST_M,
        TEPUI_COAST_M,
        place_cliff,
        tepui_group,
    )
    from map_maker.terrain.pipeline.wonder_geometry import path_normals

    mesh = build_mesh(60_000, RADIUS, 14)
    land = mesh.xyz[:, 2] > -0.3
    coast = coast_distance(mesh, land)
    # Ground rising towards +x: the cliff's high side faces up that slope.
    ground = np.where(land, 1500.0 + 1000.0 * mesh.xyz[:, 0], 0.0)
    cliffs = place_cliff(mesh, land, coast, ground, np.random.default_rng(3))
    assert len(cliffs) == 1
    axis, height = cliffs.paths[0], float(cliffs.height_m[0])
    tree = KDTree(mesh.xyz)
    nodes = tree.query(axis)[1]
    assert np.all(land[nodes] & (coast[nodes] > CLIFF_COAST_M))
    reach = 0.5 * CLIFF_BACK * height / RADIUS
    normals = path_normals(axis)
    high, low = (
        ground[tree.query(np.cos(reach) * axis + sign * np.sin(reach) * normals)[1]].mean()
        for sign in (1, -1)
    )
    assert high > low - 50.0  # never raised on the clearly lower side
    tepuis = tepui_group(mesh, land, coast, np.random.default_rng(3))
    assert len(tepuis) >= 1
    sites = tree.query(tepuis.xyz)[1]
    assert np.all(land[sites] & (coast[sites] > TEPUI_COAST_M))
    apart = np.arccos(np.clip(tepuis.xyz @ tepuis.xyz.T, -1, 1)) * RADIUS
    np.fill_diagonal(apart, np.inf)
    assert np.all(apart > 2 * tepuis.radius_m.min())


def test_a_random_chasm_lies_inland_with_shallower_side_canyons() -> None:
    from scipy.spatial import KDTree

    from map_maker.terrain.pipeline.planet_forcing import coast_distance
    from map_maker.terrain.pipeline.planet_mesh import build_mesh
    from map_maker.terrain.pipeline.planet_wonders import (
        CHASM_DEPTH_M,
        CHASM_LENGTH_M,
        CHASM_MIN_DEPTH_M,
        CHASM_WIDTH_M,
        place_chasm,
    )
    from map_maker.terrain.pipeline.wonder_geometry import FLOOR_M, footprint

    mesh = build_mesh(60_000, RADIUS, 14)
    land = mesh.xyz[:, 2] > -0.3
    coast = coast_distance(mesh, land)
    ground = np.where(land, 1500.0 + 1000.0 * mesh.xyz[:, 0], 0.0)
    chasms = place_chasm(mesh, land, coast, ground, np.random.default_rng(3))
    assert len(chasms) >= 4  # the chasm and its side canyons
    axis, depth = chasms.paths[0], chasms.depth_m[0]
    nodes = KDTree(mesh.xyz).query(axis)[1]
    assert np.all(land[nodes] & (coast[nodes] > 2 * CHASM_WIDTH_M))
    length = np.arccos(np.clip(axis[0] @ axis[-1], -1, 1)) * RADIUS
    assert CHASM_LENGTH_M[0] <= length <= CHASM_LENGTH_M[1]
    assert depth.mean() >= CHASM_MIN_DEPTH_M and depth.max() <= CHASM_DEPTH_M
    # The floor stays above the sea where the ground is low.
    assert np.all(ground[nodes] - depth > 0.9 * FLOOR_M)
    assert np.all(chasms.width_m[1:] < chasms.width_m[0])
    assert all(d.max() < depth.max() for d in chasms.depth_m[1:])
    # Kept off other landmarks.
    away = place_chasm(
        mesh, land, coast, ground, np.random.default_rng(3),
        footprint(mesh, axis[len(axis) // 2][None], np.array([600e3])),
    )
    gap = np.arccos(np.clip(away.paths[0] @ axis[len(axis) // 2], -1, 1)) * RADIUS
    assert gap.min() > 600e3


def test_a_shattered_volcano_opens_towards_its_breach_over_a_debris_field() -> None:
    from map_maker.terrain.pipeline.planet_volcanism import (
        breach_azimuth,
        edifice_height,
        shattered_volcano,
    )
    from map_maker.terrain.pipeline.wonder_geometry import destination

    site = np.array([1.0, 0.0, 0.0])
    volcano = shattered_volcano(site, 35e3, np.random.default_rng(4))
    breach = float(breach_azimuth(site[None])[0])

    def at(azimuth: float, radii: float) -> float:
        point = destination(site, azimuth, radii * 35e3 / RADIUS)
        return float(edifice_height(point[None], RADIUS, volcano)[0])

    # The amphitheatre: the flank towards the breach is far lower than opposite.
    assert at(breach, 0.5) < 0.6 * at(breach + np.pi, 0.5)
    # A debris field beyond the base towards the breach, nothing on the far side.
    assert at(breach, 1.6) > 50.0
    assert at(breach + np.pi, 1.6) == 0.0


def test_the_giant_active_volcano_erupts_lava_ash_and_a_glowing_vent() -> None:
    from map_maker.terrain.pipeline.planet_eruptions import erupt, eruption_cover
    from map_maker.terrain.pipeline.planet_volcanism import fire_mountain
    from map_maker.terrain.pipeline.wonder_geometry import destination

    site = np.array([1.0, 0.0, 0.0])
    volcano = fire_mountain(site, None, np.random.default_rng(4))
    assert 6500.0 <= volcano.height_m[0] <= 8500.0 and volcano.active[0]
    radius = float(volcano.radius_m[0])
    # The wind blows towards the east.
    eruptions = erupt(volcano.xyz, volcano.radius_m, np.ones(1), np.zeros(1), RADIUS,
                      np.random.default_rng(4))
    assert len(eruptions.flows) >= 5
    downwind = destination(site, np.pi / 2, 1.2 * radius / RADIUS)
    upwind = destination(site, -np.pi / 2, 1.2 * radius / RADIUS)
    middles = np.stack([flow[len(flow) // 2] for flow in eruptions.flows])
    lava, ash, glow = eruption_cover(
        np.vstack([site, downwind, upwind, middles]), RADIUS, eruptions
    )
    assert glow[0] == pytest.approx(1.0)
    assert ash[1] > 0.5 and ash[2] == 0.0
    assert np.median(lava[3:]) > 0.4


def test_wonder_overlays_paint_lava_black_and_vents_glowing() -> None:
    from map_maker.terrain.adapters.planet_natural import land_colour
    from map_maker.terrain.pipeline.planet_cover import LocalClimate, land_cover
    from map_maker.terrain.pipeline.planet_wonders import WonderCover

    shape = (1, 3)
    points = np.tile([1.0, 0.0, 0.0], (3, 1))

    def fill(value: float) -> np.ndarray:
        return np.full(shape, value)

    climate = LocalClimate(fill(15.0), fill(22.0), fill(900.0), fill(800.0), None)
    cover = land_cover(points, RADIUS, climate, fill(0.0))
    overlay = WonderCover(
        np.array([[0.0, 1.0, 0.0]]), np.zeros(shape), np.array([[0.0, 0.0, 1.0]]),
        np.zeros(shape), np.zeros(shape),
    )
    rgb = land_colour(points, RADIUS, climate, cover, fill(0.0), fill(1.0), overlay=overlay)[0]
    plain, lava, vent = rgb
    assert lava.sum() < 0.5 * plain.sum()  # fresh lava is black
    assert vent[0] > 200 and vent[0] > 2 * vent[2]  # the vent glows orange


def test_rock_shows_on_gentle_slopes_above_the_treeline_but_not_under_forest() -> None:
    """On Earth's alpine ground drawn alike, slopes of 0.25 are mostly bare rock and
    scree; forest belts at that slope are under a tenth bare.
    """
    from map_maker.terrain.adapters.planet_natural import ROCK, land_colour
    from map_maker.terrain.pipeline.planet_cover import LocalClimate, land_cover

    shape = (1, 2)
    points = np.tile([1.0, 0.0, 0.0], (2, 1))

    def fill(value: float) -> np.ndarray:
        return np.full(shape, value)

    slopes = np.array([[0.0, 0.25]])  # flat and gentle, on regional pixels
    alpine = LocalClimate(fill(-4.0), fill(4.0), fill(600.0), fill(350.0), None)
    forest = LocalClimate(fill(14.0), fill(22.0), fill(1500.0), fill(800.0), None)
    rock = np.asarray(ROCK, dtype=np.float64)

    def towards_rock(climate: LocalClimate) -> float:
        """How much nearer the gentle slope's colour is to rock than flat ground's."""
        cover = land_cover(points, RADIUS, climate, slopes, slope_scale=3.5)
        rgb = land_colour(points, RADIUS, climate, cover, slopes, fill(1.0), slope_scale=3.5)[0]
        flat, gentle = np.linalg.norm(rgb - rock, axis=1)
        return float(flat - gentle)

    assert towards_rock(alpine) > 15.0
    assert abs(towards_rock(forest)) < 1.0


def test_an_oasis_greens_the_desert_around_a_spring_pond() -> None:
    from map_maker.terrain.pipeline.planet_waters import Oases, oasis_cover, oasis_relief
    from map_maker.terrain.pipeline.wonder_geometry import destination

    centre = np.array([1.0, 0.0, 0.0])
    oases = Oases(centre[None], np.array([10e3]))
    points = np.stack([destination(centre, 0.3, d / RADIUS) for d in (0.0, 5e3, 30e3)])
    green, pond = oasis_cover(points, RADIUS, oases)
    relief = oasis_relief(points, RADIUS, oases)
    assert pond[0] == pytest.approx(1.0) and green[0] > 0.6
    assert green[2] == 0.0 and pond[2] == 0.0 and relief[2] == 0.0
    assert relief[0] < -10.0  # the spring pond lies in a hollow


def test_a_river_splits_across_a_low_divide_and_reaches_the_sea_twice(
    world_path: Path,
) -> None:
    from map_maker.terrain.pipeline.planet_waters import (
        FORK_INLAND_M,
        FORK_MOUTHS_APART_M,
        find_fork,
        split_river,
    )

    result = generate_planet(open_world(world_path), replace(FAST, climate_passes=0))
    lakes = result.lakes
    found = find_fork(
        result.mesh, result.land, result.coast_m, result.elevation_m, lakes,
        np.random.default_rng(1),
    )
    assert found is not None
    split, branch = found
    receiver = lakes.flow.receiver
    after, forks = split_river(result.mesh, lakes, split, branch, 0.4)
    moved = float(forks.discharge_m3_s[0])
    assert moved == pytest.approx(0.4 * lakes.discharge_m3_s[split])
    below = int(receiver[split])
    # The river runs on over land below the split: it does not fork at its mouth.
    assert result.land[below]
    assert after.discharge_m3_s[below] == pytest.approx(lakes.discharge_m3_s[below] - moved)
    assert after.discharge_m3_s[branch] == pytest.approx(lakes.discharge_m3_s[branch] + moved)
    assert after.flow.area_m2[branch] > lakes.flow.area_m2[branch]
    # The two courses end in different places.
    def mouth(node: int) -> int:
        while receiver[node] >= 0:
            node = int(receiver[node])
        return node

    assert mouth(below) != mouth(branch)
    # Well inland, and the two courses reach the sea far apart: not a delta.
    assert result.coast_m[split] > FORK_INLAND_M
    apart = np.arccos(np.clip(
        result.mesh.xyz[mouth(below)] @ result.mesh.xyz[mouth(branch)], -1, 1
    )) * RADIUS
    assert apart > FORK_MOUTHS_APART_M


def test_aging_rounds_a_crater_fills_its_floor_and_cuts_gullies() -> None:
    from map_maker.terrain.pipeline.planet_aging import Aging, age_wonder
    from map_maker.terrain.pipeline.planet_wonders import (
        Craters,
        Wonders,
        crater_relief,
        wonder_relief,
    )
    from map_maker.terrain.pipeline.wonder_geometry import destination

    centre = np.array([1.0, 0.0, 0.0])
    craters = Craters(centre[None], np.array([60e3]), np.array([900.0]))
    patch = age_wonder(
        centre, 160e3, RADIUS, lambda p, d: crater_relief(p, RADIUS, craters, d),
        lambda p: np.full(len(p), 1500.0), lambda p: np.full(len(p), 5e-6), None,
        age_myr=20.0, area_exponent=0.45, seed=3, kind="crater", members=(0,),
    )
    fresh = replace(Wonders.empty(), craters=craters)
    aged = replace(fresh, aging=Aging((patch,)))

    def change(points: np.ndarray) -> np.ndarray:
        return wonder_relief(points, RADIUS, aged) - wonder_relief(points, RADIUS, fresh)

    def ring(distance: float, count: int = 24) -> np.ndarray:
        return np.stack([
            destination(centre, a, distance / RADIUS) for a in np.linspace(0, 6.2, count)
        ])

    rim = ring(60e3)
    assert np.median(wonder_relief(rim, RADIUS, aged)) < np.median(
        wonder_relief(rim, RADIUS, fresh)
    ) - 10.0  # the rim wears down
    assert np.median(change(ring(28e3))) > 0.0  # the trough fills
    assert np.all(np.abs(change(ring(158e3))) < 1.0)  # nothing changes beyond the patch
    # Gullies: the outer flank is cut unevenly around the crater.
    assert np.std(change(ring(80e3, 200))) > 2.0


def test_creep_spreads_a_bump_as_diffusion_does_even_beside_coincident_nodes() -> None:
    from scipy.spatial import Delaunay

    from map_maker.terrain.pipeline.planet_aging import creep
    from map_maker.terrain.pipeline.planet_mesh import mesh_from_triangles
    from map_maker.terrain.pipeline.planet_patch import forward_aeqd, inverse_aeqd, regional_mesh

    region = regional_mesh(0.0, 0.0, 40.0, 1.0, RADIUS, 5)
    # Jitter can put two nodes a metre apart; their huge cotangent weight is
    # what made explicit creep take a hundred thousand substeps.
    plane = region.plane_m
    plane = np.vstack([plane, plane[int(np.argmin(np.hypot(*plane.T)))] + [1.0, 0.0]])
    crowded = mesh_from_triangles(
        inverse_aeqd(plane[:, 0], plane[:, 1], 0.0, 0.0, RADIUS),
        Delaunay(plane).simplices.astype(np.int64), RADIUS,
    )
    assert crowded.length_m.min() < 1.5
    width2, diffusion = 5e3**2, 1e7  # a 5 km bump; 0.5 m²/yr for 20 Myr
    meshes = ((region.mesh, region.boundary), (crowded, np.append(region.boundary, False)))
    for mesh, fixed in meshes:
        r2 = np.sum(forward_aeqd(mesh.xyz, 0.0, 0.0, RADIUS) ** 2, axis=1)
        h = 1000.0 + 500.0 * np.exp(-r2 / width2)
        out = creep(mesh, h, fixed, diffusion)
        grown = width2 + 4 * diffusion  # a Gaussian stays Gaussian under diffusion
        exact = 1000.0 + 500.0 * width2 / grown * np.exp(-r2 / grown)
        assert np.abs(out - exact).max() < 8.0  # of a 300 m drop at the peak
        assert np.all((out >= 1000.0 - 1e-6) & (out <= 1500.0))
        assert np.array_equal(out[fixed], h[fixed])


def test_aged_wonders_are_built_saved_and_listed(world_path: Path, tmp_path: Path) -> None:
    from map_maker.terrain.adapters.planet_load import read_planet_parent
    from map_maker.terrain.application.planet import export_planet, generate_planet_run

    run = generate_planet_run(
        open_world(world_path).project, None, replace(FAST, climate_passes=0),
        wonder_settings=WonderSettings(("crater",), 15.0),
    )
    aging = run.result.wonders.aging
    assert len(aging) == len(run.result.wonders.craters) >= 1
    assert all(patch.age_myr == 15.0 for patch in aging.patches)
    loaded = read_planet_parent(export_planet(run, tmp_path / "planet", width=128).parent)
    reloaded = loaded.parent.wonders
    assert reloaded is not None and len(reloaded.aging) == len(aging)
    first, again = aging.patches[0], reloaded.aging.patches[0]
    assert np.allclose(again.relief_m, first.relief_m, atol=0.01)
    assert (again.kind, again.members) == (first.kind, first.members) == ("crater", (0,))


def _pictures(manifest: dict[str, dict[str, object]]) -> set[str]:
    return {name for name in manifest["outputs"] if name.endswith(".png")}


def test_nodes_the_plate_walk_misses_take_the_nearest_centre(
    mesh: SphereMesh, monkeypatch: pytest.MonkeyPatch
) -> None:
    from typing import Any

    from map_maker.terrain.pipeline import planet_tectonics

    land = mesh.xyz[:, 2] > 0.2
    coast = coast_distance(mesh, land)
    whole = planet_tectonics.plate_tectonics(mesh, land, coast, 11).plate
    assert (whole >= 0).all()
    walk = planet_tectonics.multi_source_nearest
    missed = np.arange(0, mesh.size, 7)
    calls: list[int] = []

    def part(*args: Any) -> tuple[Any, Any]:
        distance, owner = walk(*args)
        calls.append(1)
        if len(calls) == 1:  # the first walk is the one that assigns plates
            owner[missed] = -1
        return distance, owner

    monkeypatch.setattr(planet_tectonics, "multi_source_nearest", part)
    plate = planet_tectonics.plate_tectonics(mesh, land, coast, 11).plate
    rng = np.random.default_rng([11, 4040])
    centres = rng.normal(size=(planet_tectonics.PLATE_COUNT, 3))
    centres /= np.linalg.norm(centres, axis=1)[:, None]
    assert np.array_equal(plate[missed], np.argmax(mesh.xyz[missed] @ centres.T, axis=1))
    reached = np.setdiff1d(np.arange(mesh.size), missed)
    assert np.array_equal(plate[reached], whole[reached])


def test_a_build_with_fewer_maps_holds_the_same_planet(world_path: Path, tmp_path: Path) -> None:
    from map_maker.terrain.application.planet import export_planet, generate_planet_run

    run = generate_planet_run(open_world(world_path).project, None, FAST)
    paths = (
        export_planet(run, tmp_path / "full", width=128),
        export_planet(run, tmp_path / "quick", width=128, maps=("relief",)),
        export_planet(run, tmp_path / "some", width=128, maps=("atlas", "koppen")),
    )
    full, quick, some = (json.loads(path.read_text(encoding="utf-8")) for path in paths)
    assert _pictures(quick) == {"relief.png"}
    assert _pictures(some) == {"relief.png", "atlas.png", "koppen.png"}
    assert _pictures(full) > _pictures(some)

    # Fewer pictures, the same planet: the data files, the relief and the base identity.
    assert set(quick["outputs"]) - _pictures(quick) == set(full["outputs"]) - _pictures(full)
    for name in ("relief.png", "elevation.tif", "rivers.geojson", "lakes.geojson"):
        assert quick["outputs"][name] == full["outputs"][name]
    with (
        np.load(paths[0].parent / "planet.npz") as whole,
        np.load(paths[1].parent / "planet.npz") as brief,
    ):
        assert whole.files == brief.files
        assert np.array_equal(whole["elevation_m"], brief["elevation_m"])
    assert quick["base_sha256"] == full["base_sha256"]
    assert quick["build_sha256"] != full["build_sha256"]
    schema = json.loads(
        (ROOT / "schemas/world/planet-build-v2.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator(schema).validate(quick)

    with pytest.raises(ValueError, match="Unknown map: satellite"):
        export_planet(run, tmp_path / "bad", width=128, maps=("satellite",))
    assert not (tmp_path / "bad").exists()


def test_the_command_line_writes_only_the_maps_asked_for(
    world_path: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from map_maker.cli import main

    target = tmp_path / "planet"
    status = main([
        "world", "planet", str(world_path), "--output", str(target), "--nodes", "12000",
        "--duration-myr", "6", "--calibrate", "1", "--width", "128", "--maps", "Relief",
    ])
    assert status == 0
    manifest = json.loads((target / "manifest.json").read_text(encoding="utf-8"))
    assert _pictures(manifest) == {"relief.png"}
    out = capsys.readouterr().out
    assert "see relief.png." in out and "atlas.png" not in out


def test_crater_rims_are_scalloped_rather_than_circular() -> None:
    from map_maker.terrain.pipeline.planet_wonders import Craters, crater_relief
    from map_maker.terrain.pipeline.wonder_geometry import destination

    centre = np.array([1.0, 0.0, 0.0])
    craters = Craters(centre[None], np.array([100e3]), np.array([1000.0]))
    azimuths = np.linspace(0, 2 * np.pi, 90, endpoint=False)
    distances = np.linspace(60e3, 140e3, 161)
    points = np.stack([
        destination(centre, a, d / RADIUS) for a in azimuths for d in distances
    ])
    h = crater_relief(points, RADIUS, craters).reshape(len(azimuths), -1)
    rim = distances[np.argmax(h, axis=1)]  # the rim crest along each azimuth
    assert np.std(rim) > 3e3  # it wanders by kilometres around the crater


def test_waterfalls_mark_rivers_only_where_they_drop_over_steep_ground() -> None:
    from map_maker.terrain.adapters.planet_natural import paint_falls

    rivers = np.zeros((20, 20))
    rivers[10, :] = 1.0
    slope = np.full((20, 20), 0.02)
    slope[:, 12:14] = 0.8  # a cliff across the river
    rgb = np.full((20, 20, 3), 80.0)
    painted = paint_falls(rgb, rivers, slope, 0.2)
    assert painted[10, 12:14].mean() > 150  # white spray at the fall
    assert np.allclose(painted[10, :8], 80.0)  # the river elsewhere is untouched
    assert np.allclose(painted[2, 12:14], 80.0)  # and so is the cliff away from it


def test_world_maps_draw_rivers_that_run_dry_dashed(world_path: Path) -> None:
    from map_maker.terrain.adapters.planet_natural import SECONDS_PER_YEAR, river_layer
    from map_maker.terrain.adapters.planet_render import planet_rasters

    result = generate_planet(open_world(world_path), FAST)
    raster = planet_rasters(result, 512).raster
    area = result.flow.area_m2

    def drawn(runoff_mm: float) -> tuple[float, float]:
        """River ink in full and dashed where every basin runs off ``runoff_mm`` a year."""
        lakes = replace(result.lakes, discharge_m3_s=area * runoff_mm / 1000 / SECONDS_PER_YEAR)
        full, dashed, _ = river_layer(replace(result, lakes=lakes), raster, 25_000.0)
        return float(full.sum()), float(dashed.sum())

    # Rivers draining 25,000 km² of a desert running off 5 mm a year run dry part
    # of the year, as Earth's do: they are drawn, only as dashes. Where every
    # basin runs off a metre a year, the same rivers run all year.
    dry_full, dry_dashed = drawn(5.0)
    wet_full, wet_dashed = drawn(1000.0)
    assert dry_full == 0.0 and dry_dashed > 20.0
    assert wet_dashed == 0.0 and wet_full > dry_dashed


def test_coast_pixels_get_their_share_of_land() -> None:
    from map_maker.terrain.adapters.planet_render import edge_coverage

    # A disc of radius 12.3 pixels centred between pixel centres.
    rows, columns = np.mgrid[0:40, 0:40] + 0.5

    def inside(row: np.ndarray, column: np.ndarray) -> np.ndarray:
        return np.hypot(row - 20.2, column - 19.7) < 12.3

    mask = inside(rows, columns)
    cover = edge_coverage(mask, inside, samples=8)
    assert abs(cover.sum() - pi * 12.3**2) < 1.0  # the disc's area, not its pixel count
    edge = (cover > 0) & (cover < 1)
    assert edge.sum() > 60  # the rim is shaded all round
    far = np.hypot(rows - 20.2, columns - 19.7)
    assert np.all(cover[far < 10] == 1.0) and np.all(cover[far > 15] == 0.0)


def test_coast_pixels_mix_land_and_sea_colours_by_their_share() -> None:
    from map_maker.terrain.adapters.planet_natural import blend_coast

    land = np.zeros((6, 8), dtype=bool)
    land[:, :4] = True
    cover = land.astype(np.float64)
    cover[:, 3], cover[:, 4] = 0.75, 0.25  # the coast runs through columns 3 and 4
    land_rgb = np.where(land[..., None], np.full(3, 200.0), -1e6)  # undefined off land
    sea_rgb = np.where(land[..., None], -1e6, np.full(3, 40.0))  # undefined at sea
    rgb = blend_coast(land_rgb, sea_rgb, land, cover)
    assert np.allclose(rgb[:, 3], 0.75 * 200 + 0.25 * 40)
    assert np.allclose(rgb[:, 4], 0.25 * 200 + 0.75 * 40)
    assert np.allclose(rgb[:, :3], 200.0) and np.allclose(rgb[:, 5:], 40.0)


def test_the_map_hover_names_wonders() -> None:
    from map_maker.terrain.pipeline.planet_waters import Oases
    from map_maker.terrain.pipeline.planet_wonders import Craters, Wonders, wonder_at
    from map_maker.terrain.pipeline.wonder_geometry import destination

    centre = np.array([1.0, 0.0, 0.0])
    wonders = replace(
        Wonders.empty(),
        craters=Craters(centre[None], np.array([100e3]), np.array([1000.0])),
        oases=Oases(np.array([[0.0, 1.0, 0.0]]), np.array([10e3])),
    )
    assert wonder_at(destination(centre, 1.0, 50e3 / RADIUS), RADIUS, wonders) == "Impact crater"
    assert wonder_at(np.array([0.0, 1.0, 0.0]), RADIUS, wonders) == "Oasis"
    assert wonder_at(np.array([0.0, 0.0, 1.0]), RADIUS, wonders) is None


def test_wonders_are_a_pass_on_the_base_planet(world_path: Path) -> None:
    from map_maker.terrain.application.planet import (
        apply_wonders,
        base_identity,
        generate_planet_run,
        planet_identity,
    )
    from map_maker.terrain.pipeline.planet import finish_planet

    project = open_world(world_path).project
    settings = replace(FAST, climate_passes=0)
    run = generate_planet_run(
        project, None, settings, wonder_settings=WonderSettings(("crater", "chasm")),
    )
    planet_base = run.generated_base()
    base, result = planet_base.planet, run.result
    # The base planet has no wonders; the planet adds them on top of it.
    assert len(base.wonders) == 0 and not np.any(base.wonder_m) and not np.any(base.crater_floor_m)
    assert len(result.wonders.craters) >= 1 and len(result.wonders.chasms) >= 1
    assert np.any(result.crater_floor_m != 0) and np.any(result.wonder_m < 0)
    assert np.array_equal(result.forcing.erodibility, base.forcing.erodibility)
    # Without wonders the pass gives the base planet back.
    kept = base.elevation_m.copy()
    plain = finish_planet(planet_base)
    assert np.array_equal(plain.elevation_m, kept) and np.array_equal(base.elevation_m, kept)
    # The same pass again gives the same planet, as one generation would.
    again = generate_planet(
        open_world(world_path), settings, wonder_settings=WonderSettings(("crater", "chasm"))
    )
    assert np.array_equal(again.elevation_m, result.elevation_m)
    # Identities: the base outlasts wonder changes; the planet's does not.
    assert run.base_sha256 == base_identity(project, None, settings, run.runtime)
    # A run draws only the map its caller shows first; the others wait until asked for.
    other = apply_wonders(
        run, WonderSettings(("tepui",)), None, shown=("Political", "Planet relief"),
        preview_width=256,
    )
    assert [label for label in other.maps.labels if other.maps.image(label)] == ["Planet relief"]
    assert not any(run.maps.image(label) for label in run.maps.labels)
    assert other.base_sha256 == run.base_sha256 and other.base is run.base
    assert planet_identity(other) != planet_identity(run)
    assert len(other.result.wonders.tepuis) >= 1 and len(other.result.wonders.craters) == 0


def test_placed_wonders_replace_random_ones_and_keep_their_own_shapes(world_path: Path) -> None:
    from map_maker.terrain.domain.world_wonders import WorldWonder, WorldWonders
    from map_maker.terrain.pipeline.planet import finish_planet, generate_base
    from map_maker.terrain.pipeline.planet_volcanism import SHATTERED, STRATO, TITAN, WONDER

    world = open_world(world_path)
    base = generate_base(world, replace(FAST, climate_passes=0), sample_recipe(world_path))
    plain = base.planet
    frame = world.project.frame
    inland = np.argsort(np.where(plain.land, plain.coast_m, -1.0))[::-1]
    first = int(inland[0])
    # A second inland site well away from the first.
    far = next(
        int(k) for k in inland[1:]
        if plain.mesh.xyz[k] @ plain.mesh.xyz[first] < np.cos(1500e3 / plain.mesh.radius_m)
    )

    def source(node: int) -> tuple[float, float]:
        x, y, z = plain.mesh.xyz[node]
        lonlat = (float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z))))
        return frame.lonlat_to_source(lonlat)

    # A chasm between two inland sites 300-600 km apart, away from both.
    reach = np.arccos(np.clip(plain.mesh.xyz @ plain.mesh.xyz[far], -1, 1)) * RADIUS
    rift = next(
        int(k) for k in inland
        if reach[k] > 900e3 and plain.mesh.xyz[k] @ plain.mesh.xyz[first] < np.cos(900e3 / RADIUS)
    )
    span = np.arccos(np.clip(plain.mesh.xyz @ plain.mesh.xyz[rift], -1, 1)) * RADIUS
    rift_end = next(int(k) for k in inland if 300e3 < span[k] < 600e3)
    # A cliff and a tepui near the crater; hand-placed wonders may overlap.
    scarp_end = next(int(k) for k in inland if 300e3 < reach[k] < 700e3)
    mesa = next(int(k) for k in inland if 200e3 < reach[k] < 600e3 and k != scarp_end)
    blast = next(int(k) for k in inland if 700e3 < reach[k] < 1100e3)
    the_rift = WorldWonder(
        "wonder-rift", "The Rift", "chasm", source(rift), 5, 40.0, source(rift_end)
    )
    placed = WorldWonders(world.project, (
        WorldWonder("wonder-sky", "Skyfather", "titan", source(first), 1, 400.0),
        WorldWonder("wonder-eye", "The Eye", "crater", source(far), 2, 200.0),
        the_rift,
        WorldWonder("wonder-wall", "The Wall", "cliff", source(far), 3, 1.5, source(scarp_end)),
        WorldWonder("wonder-mesa", "High Table", "tepui", source(mesa), 4, 80.0),
        WorldWonder("wonder-blast", "The Ruin", "shattered", source(blast), 6, 60.0),
        WorldWonder("wonder-fire", "Firemount", "active", source(rift_end), 7, 120.0),
    ))
    # Random craters and titans are asked for too; the placed ones replace them.
    result = finish_planet(base, WonderSettings(("titan", "crater")), placed)
    titans = result.volcanoes.subset(result.volcanoes.setting == TITAN)
    assert len(titans) == 1
    assert titans.xyz[0] @ plain.mesh.xyz[first] > np.cos(0.5 * plain.mesh.spacing_m / RADIUS)
    assert titans.radius_m[0] == pytest.approx(200e3)
    craters = result.wonders.craters
    assert len(craters) == 1
    assert craters.xyz[0] @ plain.mesh.xyz[far] > np.cos(0.5 * plain.mesh.spacing_m / RADIUS)
    assert craters.radius_m[0] == pytest.approx(100e3)
    chasms = result.wonders.chasms
    assert len(chasms) >= 4 and chasms.width_m[0] == pytest.approx(40e3)
    near = np.cos(0.5 * plain.mesh.spacing_m / RADIUS)
    assert chasms.paths[0][0] @ plain.mesh.xyz[rift] > near
    assert chasms.paths[0][-1] @ plain.mesh.xyz[rift_end] > near
    cliffs, tepuis = result.wonders.cliffs, result.wonders.tepuis
    assert len(cliffs) == 1 and cliffs.height_m[0] == pytest.approx(1500.0)
    assert cliffs.paths[0][0] @ plain.mesh.xyz[far] > near
    assert len(tepuis) == 1 and tepuis.radius_m[0] == pytest.approx(40e3)
    wonder = result.volcanoes.subset(result.volcanoes.setting == WONDER)
    assert sorted(wonder.kind.tolist()) == [STRATO, SHATTERED]
    assert wonder.radius_m[wonder.kind == SHATTERED][0] == pytest.approx(30e3)
    assert wonder.active[wonder.kind == STRATO].all()
    assert len(result.wonders.eruptions) == 1 and len(result.wonders.eruptions.flows) >= 5
    assert np.any(result.wonder_m != 0)
    assert result.placed == placed
    # Each wonder draws its shape from its own seed: another chasm placed before
    # it changes nothing, and a new seed gives it a new shape.
    gorge = WorldWonder("wonder-gorge", "The Gorge", "chasm", source(far), 8, 30.0,
                        source(scarp_end))
    alone = finish_planet(base, wonders=WorldWonders(world.project, (the_rift,))).wonders.chasms
    pair = finish_planet(
        base, wonders=WorldWonders(world.project, (gorge, the_rift))
    ).wonders.chasms
    start = next(i for i, path in enumerate(pair.paths) if path[0] @ alone.paths[0][0] > 1 - 1e-12)
    assert start > 0
    for a, b in zip(pair.paths[start:], alone.paths, strict=True):
        assert np.array_equal(a, b)
    reseeded = finish_planet(
        base, wonders=WorldWonders(world.project, (replace(the_rift, seed=9),))
    ).wonders.chasms
    assert not np.array_equal(reseeded.paths[0], alone.paths[0])
    # A wonder in the sea is reported, not moved.
    sea = int(np.argmax(np.where(plain.land, -1.0, -plain.elevation_m)))
    shore = int(np.argmin(np.where(plain.land, np.inf, span)))
    for wet in (
        WorldWonder("wonder-wet", "Wet", "crater", source(sea), 1),
        WorldWonder("wonder-wet", "Wet", "chasm", source(rift), 1, None, source(shore)),
        WorldWonder("wonder-wet", "Wet", "cliff", source(rift), 1, None, source(shore)),
        WorldWonder("wonder-wet", "Wet", "tepui", source(sea), 1),
        WorldWonder("wonder-wet", "Wet", "active", source(sea), 1),
        WorldWonder("wonder-wet", "Wet", "oasis", source(sea), 1),
    ):
        with pytest.raises(ValueError, match=r"Wet.*sea"):
            finish_planet(base, wonders=WorldWonders(world.project, (wet,)))
    # A splitting river must be placed near a large river.
    dry = WorldWonders(world.project, (WorldWonder("wonder-dry", "Dry", "fork", source(sea), 1),))
    with pytest.raises(ValueError, match=r"Dry: no large river"):
        finish_planet(base, wonders=dry)
    # Where one fits, it sends the share of water it is given down the other basin.
    from map_maker.terrain.pipeline.planet_waters import find_fork

    found = find_fork(
        plain.mesh, plain.land, plain.coast_m, plain.elevation_m, plain.lakes,
        np.random.default_rng(1),
    )
    assert found is not None
    fork = WorldWonder("wonder-fork", "Two Ways", "fork", source(found[0]), 9,
                       options=(("share_pct", 40.0),))
    forks = finish_planet(base, wonders=WorldWonders(world.project, (fork,))).wonders.forks
    split = int(np.argmax(plain.mesh.xyz @ forks.split_xyz[0]))
    assert forks.discharge_m3_s[0] == pytest.approx(0.4 * plain.lakes.discharge_m3_s[split])


def test_volcanoes_drawn_at_pixel_scale_are_not_shaded_as_marbles(
    world_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from scipy.ndimage import binary_dilation

    import map_maker.terrain.adapters.planet_natural as natural
    from map_maker.terrain.adapters.planet_render import planet_rasters
    from map_maker.terrain.pipeline.planet_volcanism import edifice_height

    result = generate_planet(open_world(world_path), FAST)
    rasters = planet_rasters(result, 1024)
    raster, land, z = rasters.raster, rasters.land_px, rasters.elevation_m

    def fields(share: float) -> natural.DisplayFields:
        monkeypatch.setattr(natural, "EDIFICE_SHADE", share)
        return natural.display_fields(
            result, raster, land, np.where(land, z, 0.0), np.where(land, 0.0, z),
            rasters.islands_px,
        )

    sharp = edifice_height(raster.queries, result.mesh.radius_m, result.volcanoes)
    sharp = sharp.reshape(raster.shape)
    cones = land & (sharp > 300)
    assert cones.sum() > 20
    lit, glossy = fields(natural.EDIFICE_SHADE), fields(1.0)
    # Cones are lit less harshly than full exaggeration would light them...
    assert np.std(lit.light[cones]) < 0.8 * np.std(glossy.light[cones])
    # ...while the rest of the map and every slope (rock, snow) stay as they were.
    # Gradients wrap east-west, so the neighbourhood does too.
    tiled = np.asarray(binary_dilation(np.tile(sharp > 0, 3), iterations=2), dtype=bool)
    away = ~tiled[:, sharp.shape[1] : 2 * sharp.shape[1]]
    assert np.allclose(lit.light[away], glossy.light[away])
    assert np.allclose(lit.slope, glossy.slope)


def test_volcanic_island_coasts_are_not_drawn_as_fresh_lava(world_path: Path) -> None:
    import map_maker.terrain.adapters.planet_natural as natural
    from map_maker.terrain.adapters.planet_render import planet_rasters

    result = generate_planet(open_world(world_path), replace(FAST, volcanic_islands=True))
    rasters = planet_rasters(result, 1024)
    islands = rasters.islands_px
    assert islands.sum() > 20
    land, z = rasters.land_px, rasters.elevation_m
    fields = natural.display_fields(
        result, rasters.raster, land, np.where(land, z, 0.0), np.where(land, 0.0, z), islands
    )
    # An island cone rises from the sea floor; lava and ash cover its summit,
    # by height above the sea, not the whole island down to its shore.
    shore = islands & (z < 300)
    assert shore.any() and np.all(fields.volcanic[shore] == 0)
    assert np.median(fields.volcanic[islands]) < 0.9


def test_volcanic_islands_are_off_by_default(world_path: Path) -> None:
    result = generate_planet(open_world(world_path), replace(FAST, climate_passes=0))
    assert not result.settings.volcanic_islands
    assert not result.volcanoes.emergent.any() and not result.islands.any()


def test_suggested_sites_are_plausible_repeatable_and_can_be_kept(world_path: Path) -> None:
    from collections import Counter

    from map_maker.terrain.application.planet import apply_wonders, generate_planet_run
    from map_maker.terrain.application.wonder_suggestions import keep, suggest
    from map_maker.terrain.domain.wonders import WONDERS
    from map_maker.terrain.domain.world_wonders import WorldWonders
    from map_maker.terrain.pipeline.planet_suggestions import APART_M, PER_KIND

    project = open_world(world_path).project
    run = generate_planet_run(project, None, FAST)
    found = suggest(run)
    assert found == suggest(run)  # the same planet gives the same suggestions
    counts = Counter(s.kind for s in found)
    assert {"crater", "chasm", "titan", "tepui"} <= set(counts)
    assert all(n <= PER_KIND for n in counts.values())
    frame = project.frame
    for kind in counts:
        mine = [s for s in found if s.kind == kind]
        assert [s.score for s in mine] == sorted((s.score for s in mine), reverse=True)
        lonlat = [frame.source_to_lonlat(s.position) for s in mine]
        for i, a in enumerate(lonlat):
            assert all(frame.distance_km(a, b) >= APART_M / 1e3 - 1 for b in lonlat[i + 1:])
    for s in found:
        assert 0.0 <= s.score <= 1.0 and s.reason
        assert (s.end is not None) == WONDERS[s.kind].line
        size = WONDERS[s.kind].size_km
        assert (s.size_km is None) == (size is None)
        if size is not None and s.size_km is not None:
            assert size[0] <= s.size_km <= size[1]
    # The best of each kind, kept as placed wonders, all fit the planet.
    best = {s.kind: s for s in reversed(found)}
    kept = WorldWonders(project, tuple(
        keep(s, f"{WONDERS[s.kind].label} {n}", n) for n, s in enumerate(best.values())
    ))
    applied = apply_wonders(run, WonderSettings(), kept)
    assert applied.base is run.base and len(applied.result.wonders.craters) == 1
    assert applied.maps.width == run.maps.width


def test_app_maps_are_wide_enough_for_the_mesh() -> None:
    from map_maker.terrain.application.planet import (
        DEFAULT_PREVIEW_WIDTH,
        DEFAULT_RASTER_WIDTH,
        app_map_width,
    )

    # Quick and Standard meshes show about three pixels per spacing at 2,048 px;
    # Detailed and Fine meshes need the build width.
    for nodes, width in ((50_000, DEFAULT_PREVIEW_WIDTH), (200_000, DEFAULT_PREVIEW_WIDTH),
                         (800_000, DEFAULT_RASTER_WIDTH), (3_200_000, DEFAULT_RASTER_WIDTH)):
        assert app_map_width(nodes) == width


def test_shield_volcanoes_flatten_into_an_apron_without_a_basal_cliff(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from map_maker.terrain.pipeline import planet_volcanism
    from map_maker.terrain.pipeline.planet_volcanism import (
        HOTSPOT,
        SHIELD,
        SHIELD_APRON,
        Volcanoes,
        edifice_height,
    )

    # A round shield, without the lobes, the long axis and the valleys of land volcanoes.
    for name in ("LOBE_AMPLITUDE", "LAND_ELONGATION", "VALLEY_DEPTH"):
        monkeypatch.setattr(planet_volcanism, name, 0.0)
    height, radius = 2000.0, 20e3
    shield = Volcanoes(
        np.array([[1.0, 0.0, 0.0]]), np.array([height]), np.array([radius]),
        np.array([SHIELD]), np.array([HOTSPOT]), np.array([True]), np.array([0.0]),
        np.array([0.0]), np.array([0.0]), np.array([np.nan]), np.array([False]),
    )
    distance = np.arange(0.0, 1.5 * radius, 100.0)
    angle = distance / RADIUS
    points = np.stack([np.cos(angle), np.sin(angle), np.zeros(len(angle))], axis=1)
    profile = edifice_height(points, RADIUS, shield)
    slope = -np.diff(profile) / 100.0
    # Shield flanks all the way down: no slope steeper than about 1.2 times its
    # height over its basal radius, and over the apron's outer tenth slopes fall
    # steadily to almost none where it ends.
    assert profile[0] == pytest.approx(height)
    assert np.all(slope >= 0) and slope.max() < 1.3 * height / radius
    toe = (distance[1:] > 0.9 * SHIELD_APRON * radius) & (distance[1:] < SHIELD_APRON * radius)
    assert np.all(np.diff(slope[toe]) < 0) and slope[toe][-1] < 0.3 * height / radius
    # The apron carries lava beyond the basal radius, and the edifice ends with it.
    assert profile[distance == radius][0] > 0.1 * height
    assert np.all(profile[distance >= SHIELD_APRON * radius] == 0.0)


def test_closed_lakes_are_saline_water_and_playas_crusted_in_the_middle() -> None:
    from types import SimpleNamespace
    from typing import Any, cast

    from map_maker.terrain.adapters.planet_natural import (
        LAKE,
        SALINE_LAKE,
        paint_playa,
        paint_water,
    )

    # Lake 0 drains to the sea; lake 1 is closed.
    result = cast(Any, SimpleNamespace(
        lakes=SimpleNamespace(level_m=np.array([5.0, 5.0]), endorheic=np.array([False, True]))
    ))
    lakes_px = np.full((40, 80), -1)
    lakes_px[5:35, 5:35] = 0
    lakes_px[5:35, 45:75] = 1
    painted = paint_water(np.zeros((40, 80, 3)), result, lakes_px)
    assert np.allclose(painted[20, 20], LAKE)
    assert np.allclose(painted[20, 60], SALINE_LAKE)
    # A playa disc: white crust in its middle, clay and mud towards its shore,
    # mottled throughout, and the ground around it untouched.
    n = 200
    lat, lon = np.meshgrid(
        np.radians(np.linspace(20.0, 21.0, n)), np.radians(np.linspace(30.0, 31.0, n)),
        indexing="ij",
    )
    points = np.stack(
        [np.cos(lat) * np.cos(lon), np.cos(lat) * np.sin(lon), np.sin(lat)], axis=-1
    ).reshape(-1, 3)
    rows, columns = np.mgrid[:n, :n]
    reach = np.hypot(rows - 100, columns - 100)
    playa = reach < 80
    shown = paint_playa(np.full((n, n, 3), 120.0), points, RADIUS, playa, 500.0).mean(axis=2)
    assert shown[reach < 10].mean() > shown[(reach > 75) & (reach < 79)].mean() + 15
    assert shown[playa].std() > 3
    assert np.allclose(shown[reach > 85], 120.0)


def test_a_stitched_planet_is_built_named_and_opened(world_path: Path, tmp_path: Path) -> None:
    """Relief from Earth's patches (ADR-0193) under the same world, climate and files."""
    settings = replace(FAST, relief="stitched")
    path = build_planet(world_path, tmp_path / "planet", settings=settings, maps=("relief",))
    manifest = json.loads(path.read_text(encoding="utf-8"))
    schema = json.loads(
        (ROOT / "schemas/world/planet-build-v2.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator(schema).validate(manifest)
    assert manifest["algorithms"]["patches"] == "earth-patches-v3"
    assert "planet.relief-patches" in manifest["stage_seeds"]
    assert read_planet_result(tmp_path / "planet").result.settings == settings
