# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""The planet scorecard scores what it says, on small synthetic spheres."""

import json
import math
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray

from benchmarks.planet.scorecard.__main__ import run
from benchmarks.planet.scorecard.fields import (
    Surface,
    continuity,
    distance_past_shelf_edge,
    local_relief,
    share,
    steepest_slope,
    strike,
    weighted_quantile,
)
from benchmarks.planet.scorecard.gates import (
    BOUND_BROKEN,
    FAIL,
    INFO,
    NOT_SCORED,
    PASS,
    WITHIN_BOUND,
    evaluate,
    exit_status,
)
from benchmarks.planet.scorecard.reference import (
    ACCEPTED,
    BLOCKED,
    GATE,
    INFORMATIONAL,
    REFERENCE,
    RELIEF_KINDS,
    SEA_KINDS,
    Bound,
    Gate,
    ReferenceFileError,
    band_from,
    bound_from,
    load_reference,
    round_stricter,
)
from benchmarks.planet.scorecard.regions import continents, oceans
from benchmarks.planet.scorecard.relief import ReliefFields, relief_figure
from benchmarks.planet.scorecard.sea import sea_fields, sea_figure
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

SETTINGS = {
    "relief_radius_km": 50.0, "flat_slope": 0.001, "strike_smooth_km": 25.0,
    "strike_tensor_km": 60.0, "coherence_min": 0.3, "shelf_depth_m": 200.0,
    "ice_sheet_latitude_deg": 55.0,
}


@pytest.fixture(scope="module")
def small() -> SphereMesh:
    return build_mesh(5000, 500e3, 3)  # about 12.5 km spacing on a 500 km sphere


def lat_deg(mesh: SphereMesh) -> F64:
    return np.degrees(mesh.lat)


def surface(mesh: SphereMesh, height: F64, land: B, depth: F64 | None = None) -> Surface:
    depth = np.zeros(mesh.size) if depth is None else depth
    return Surface(mesh, mesh.area_m2, np.where(land, height, 0.0), land, land.copy(),
                   np.zeros(mesh.size), np.where(land, 0.0, depth), ~land & (depth > 0))


# ----------------------------------------------------------------- weights and quantiles


def test_quantiles_and_shares_weigh_by_area() -> None:
    values = np.array([1.0, 2.0, 3.0, 4.0])
    weights = np.array([1.0, 1.0, 1.0, 7.0])
    assert weighted_quantile(values, weights, 0.5) == 4.0  # by count it would be 2 or 3
    assert weighted_quantile(values, np.ones(4), 0.5) == 2.0
    assert math.isnan(weighted_quantile(np.array([]), np.array([]), 0.5))
    within = np.ones(4, dtype=bool)
    assert share(values > 3.5, weights, within) == pytest.approx(70.0)
    assert share(values > 3.5, np.ones(4), within) == pytest.approx(25.0)


def test_the_northern_hemisphere_is_half_the_sphere_by_area(small: SphereMesh) -> None:
    north = small.xyz[:, 2] > 0
    assert share(north, small.area_m2, np.ones(small.size, dtype=bool)) == pytest.approx(50, abs=1)


# ---------------------------------------------------------------------------- relief


def test_steepest_slope_follows_a_tilted_surface(small: SphereMesh) -> None:
    gradient = 0.01
    height = 1000 + gradient * small.radius_m * small.xyz[:, 2]  # rises northward
    land = np.ones(small.size, dtype=bool)
    slope = steepest_slope(small, height, land)
    equator = np.abs(lat_deg(small)) < 10
    # The steepest of about six edge directions lies within 30 degrees of the gradient.
    assert np.all(slope[equator] <= gradient * 1.02)
    # About six edge directions: the steepest lies near the gradient on a jittered mesh.
    assert np.median(slope[equator]) == pytest.approx(gradient, rel=0.1)
    assert np.percentile(slope[equator], 5) >= 0.7 * gradient


def test_sea_neighbours_count_at_zero_metres(small: SphereMesh) -> None:
    land = np.zeros(small.size, dtype=bool)
    land[0] = True
    height = np.full(small.size, 100.0)
    slope = steepest_slope(small, height, land)
    edges = small.length_m[small.ptr[0]:small.ptr[1]]
    assert slope[0] == pytest.approx(100 / edges.min())


def test_local_relief_reaches_as_many_hops_as_the_radius(small: SphereMesh) -> None:
    land = np.ones(small.size, dtype=bool)
    height = np.zeros(small.size)
    height[0] = 1000.0
    relief = local_relief(small, height, land, 2 * small.spacing_m)
    near = {0}
    for _ in range(2):
        near |= {int(j) for i in near for j in small.nbr[small.ptr[i]:small.ptr[i + 1]]}
    assert set(np.flatnonzero(relief == 1000).tolist()) == near
    assert np.all(relief[relief != 1000] == 0)


def relief_fields_for(mesh: SphereMesh, height: F64, land: B, slope: F64, relief: F64,
                      coast_m: F64) -> ReliefFields:
    s = Surface(mesh, mesh.area_m2, height, land, land.copy(), coast_m, np.zeros(mesh.size),
                ~land)
    return ReliefFields(s, slope, relief)


def test_relief_measures_on_known_fields(small: SphereMesh) -> None:
    lat = lat_deg(small)
    land = lat > 0  # the northern hemisphere, half the sphere
    height = np.where(lat > 30, 1500.0, 300.0)  # a quarter of the sphere stands high
    slope = np.where(lat > 60, 0.05, 0.0005)
    relief = np.where(lat > 45, 1200.0, 100.0)
    coast = small.radius_m * np.radians(lat)  # distance from the equator coast
    fields = relief_fields_for(small, height, land, slope, relief, coast)
    every = np.ones(small.size, dtype=bool)
    w, keep = small.area_m2, land

    def figure(kind: str, **params: float) -> float:
        return relief_figure(kind, params, fields, SETTINGS, every, every)

    high = share(lat > 30, w, keep)
    assert high == pytest.approx(50, abs=2)  # sin 30 degrees
    assert figure("share_above", height_m=1000) == pytest.approx(high)
    assert figure("height_quantile", q=0.5) in (300.0, 1500.0)
    assert figure("flat_share") == pytest.approx(share(lat <= 60, w, keep))
    assert figure("slope_quantile", q=0.9) == 0.05
    assert figure("slope_quantile", q=0.5, relief_min_m=1000, relief_max_m=2000) == 0.0005
    assert figure("share_where", relief_min_m=500) == pytest.approx(share(lat > 45, w, keep))
    assert figure("share_where", relief_max_m=1000, height_min_m=1000, height_max_m=2000) == (
        pytest.approx(share((lat > 30) & (lat <= 45), w, keep))
    )
    belt = keep & (coast >= 25e3) & (coast < 100e3)
    assert figure("coastal_flat", coast_min_km=25, coast_max_km=100) == pytest.approx(
        share(np.ones(small.size, dtype=bool), w, belt)
    )
    north = lat > 70
    half = relief_figure("share_above", {"height_m": 1000}, fields, SETTINGS, north, every)
    assert half == 100.0  # a region restricts the land measured


def test_continuity_follows_a_ridge_along_strike(small: SphereMesh) -> None:
    lat = lat_deg(small)
    land = np.ones(small.size, dtype=bool)
    height = 1000 * np.exp(-((lat / 12) ** 2))
    along, coherence = strike(small, height, land, 0.0, 30e3)
    flank = (np.abs(lat) > 3) & (np.abs(lat) < 10)
    east = np.stack([-np.sin(small.lon), np.cos(small.lon), np.zeros(small.size)], axis=1)
    alignment = np.abs(np.einsum("ij,ij->i", along, east))
    assert np.median(alignment[flank]) > 0.95
    assert np.median(coherence[flank]) > 0.8
    band = np.abs(lat) < 10
    assert continuity(small, small.area_m2, band, along, band, 300e3) > 95
    across = np.cross(small.xyz, along)  # a step across strike leaves the band
    assert continuity(small, small.area_m2, band, across, band, 300e3) < 5


# ------------------------------------------------------------------------------- sea


def test_distance_past_the_shelf_edge_is_great_circle(small: SphereMesh) -> None:
    colat = np.pi / 2 - small.lat
    cap = colat < np.radians(20)
    distance = distance_past_shelf_edge(small, cap)
    exact = small.radius_m * (colat - np.radians(20))
    outside = ~cap
    assert np.all(distance[cap] == 0)
    assert np.allclose(distance[outside], exact[outside], atol=1.5 * small.spacing_m)


def test_sea_measures_on_known_depths(small: SphereMesh) -> None:
    colat = np.degrees(np.pi / 2 - small.lat)
    land = colat < 20
    depth = np.where(colat < 30, 100.0, np.where(colat < 90, 2000.0, 5500.0))
    s = surface(small, np.zeros(small.size), land, depth)
    fields = sea_fields(s, SETTINGS)
    every = np.ones(small.size, dtype=bool)
    w, sea = small.area_m2, s.sea

    def figure(kind: str, **params: float) -> float:
        return sea_figure(kind, params, fields, SETTINGS, every)

    assert figure("sea_share", depth_max_m=200) == pytest.approx(share(colat < 30, w, sea))
    assert figure("sea_share", depth_min_m=5000, depth_max_m=6000) == pytest.approx(
        share(colat >= 90, w, sea)
    )
    # Past the shelf edge: the shelf (colatitude below 30) counts as shallow.
    far = sea & (fields.past_m >= 200e3)
    assert figure("sea_share", depth_min_m=200, depth_max_m=3000, far_km=200) == pytest.approx(
        share(depth < 3000, w, far)
    )
    assert figure("depth_quantile", q=0.5, past_min_km=0, past_max_km=25) == 2000.0
    assert figure("depth_quantile", q=0.9, past_min_km=1000, past_max_km=10000) == 5500.0
    southern = small.xyz[:, 2] < 0
    assert sea_figure("sea_share", {"depth_min_m": 5000}, fields, SETTINGS, southern) == 100.0


# --------------------------------------------------------------------------- regions


def test_region_boxes_place_known_points() -> None:
    names = ["Paris", "Nairobi", "New Guinea", "Sydney", "Chicago", "Manaus", "Panama"]
    lon = np.array([2.35, 36.8, 141.0, 151.2, -87.6, -60.0, -79.5])
    lat = np.array([48.9, -1.3, -5.0, -33.9, 41.9, -3.1, 9.0])
    found = continents(lon, lat)
    where = {n: [k for k, m in found.items() if m[i]] for i, n in enumerate(names)}
    assert where == {"Paris": ["Eurasia"], "Nairobi": ["Africa"], "New Guinea": ["Eurasia"],
                     "Sydney": [], "Chicago": ["North America"], "Manaus": ["South America"],
                     "Panama": ["North America"]}
    seas = oceans(np.array([-40.0, -90.0, 80.0, -150.0, 0.0, -80.0]),
                  np.array([30.0, 25.0, -20.0, 0.0, -70.0, 60.0]))
    labels = [[k for k, m in seas.items() if m[i]] for i in range(6)]
    assert labels == [["Atlantic"], ["Atlantic"], ["Indian"], ["Pacific"], [], []]


# ---------------------------------------------------------------- band rule and gates


def make_gate(klass: str = GATE, land: bool = True, bound: Bound | None = None) -> Gate:
    return Gate("X1", "test", "relief" if land else "sea", klass, "%", "share_above",
                {"height_m": 1000.0}, 1, earth=20.0,
                without={"A": 17.0, "B": 21.0, "C": 19.0, "D": 20.0},
                regions={"A": 12.0, "B": 25.0, "C": 20.0, "D": 15.0} if land else {},
                band=band_from(20.0, [17.0, 21.0, 19.0, 20.0], 0.1),
                regional_band=band_from(20.0, [12.0, 25.0, 20.0, 15.0], 0.1) if land else None,
                bound=bound)


def test_the_band_is_the_leave_one_out_range_widened_by_the_allowance() -> None:
    assert band_from(20.0, [17.0, 21.0, 19.0], 0.1) == pytest.approx((15.0, 23.0))
    assert band_from(-5.0, [-6.0, -4.0], 0.1) == pytest.approx((-6.5, -3.5))
    gate = make_gate()
    assert gate.band == pytest.approx((15.0, 23.0))
    assert gate.regional_band == pytest.approx((10.0, 27.0))
    assert evaluate(gate, 15.0, [10.0, 27.0]).result == PASS  # edges are inside
    assert evaluate(gate, 23.5, [20.0]).detail == "(a)"
    missed = evaluate(gate, 20.0, [20.0, 9.0, 28.0])
    assert (missed.result, missed.detail) == (FAIL, "(b) L2 L3")
    assert evaluate(gate, float("nan"), []).result == FAIL
    sea = make_gate(land=False)
    assert evaluate(sea, 20.0, []).result == PASS  # sea gates have no part (b)


def test_bounds_are_one_allowance_worse_and_rounded_stricter() -> None:
    assert round_stricter(0.029501, "min", 3) == 0.0296
    assert round_stricter(17.896, "max", 3) == 17.8
    assert round_stricter(10.30, "min", 3) == 10.3
    assert bound_from(12.55, 22.05, "min", 0.1, 3) == 10.4
    assert bound_from(16.8, 10.96, "max", 0.1, 3) == 17.8
    assert bound_from(1.0, 22.05, "min", 0.1, 3) is None  # below zero: no bound


def test_items_accepted_for_now_fail_only_beyond_their_bound() -> None:
    bound = Bound("min", 12.0, 8.0, 13.0, 9.0)
    gate = make_gate(ACCEPTED, bound=bound)
    assert evaluate(gate, 20.0, [20.0]).result == PASS
    assert evaluate(gate, 12.5, [9.0]).result == WITHIN_BOUND
    assert evaluate(gate, 11.9, [20.0]).result == BOUND_BROKEN
    broken = evaluate(gate, 12.5, [20.0, 7.9])
    assert (broken.result, broken.detail) == (BOUND_BROKEN, "beyond the bound: L2")
    no_landmass_bound = make_gate(ACCEPTED, bound=Bound("min", 12.0, None, 13.0, 1.0))
    assert evaluate(no_landmass_bound, 12.5, [0.1]).result == WITHIN_BOUND


def test_informational_and_later_items_never_fail() -> None:
    info = make_gate(INFORMATIONAL)
    assert evaluate(info, 99.0, []).result == INFO
    later = Gate("W9", "later", "water", GATE, "", None, {}, 3)
    assert evaluate(later, None, []).result == NOT_SCORED
    outcomes = [evaluate(info, 99.0, []), evaluate(later, None, [])]
    assert exit_status(outcomes) == 0
    assert exit_status([*outcomes, evaluate(make_gate(), 99.0, [])]) == 1


# ------------------------------------------------------------------- reference file


def test_the_reference_file_is_complete_and_consistent() -> None:
    ref = load_reference()
    by_class = {k: sorted(g.id for g in ref.gates if g.klass == k)
                for k in (GATE, ACCEPTED, INFORMATIONAL, BLOCKED)}
    assert by_class[ACCEPTED][:3] == ["C2", "C3", "C4"]
    relief = {g.id: g.klass for g in ref.gates if g.group == "relief"}
    assert relief == {
        "R1": GATE, "R2": GATE, "R3a": GATE, "R3b": GATE, "R4": GATE, "R5": GATE,
        "R6": ACCEPTED, "R7": GATE, "R8": ACCEPTED, "R9": GATE, "R10": ACCEPTED, "R11": GATE,
    }
    sea = {g.id: g.klass for g in ref.gates if g.group == "sea"}
    assert sea == {"S1": GATE, "S2": INFORMATIONAL, "S3": INFORMATIONAL} | {
        f"FS{i}": GATE for i in (1, 2, 3, 4, 5, 6, 7, 8)
    } | {"FS9p10": GATE, "FS9p50": GATE, "FS9p90": GATE}
    for gate in ref.gates:
        if gate.scored:
            kinds = RELIEF_KINDS if gate.land else SEA_KINDS
            assert gate.measure in kinds
        else:
            assert gate.package > 1
        assert (gate.bound is not None) == (gate.scored and gate.klass == ACCEPTED)
    assert ref.landmass_cutoff_km2 == 17.4e6
    assert set(ref.caches) == {"relief", "sea"}
    assert all(c.dataset and c.made_by and len(c.sha256) == 64 for c in ref.caches.values())
    smallest = min(float(v) for v in ref.earth["continent_land_Mkm2"].values())
    assert smallest * 1e6 == pytest.approx(ref.landmass_cutoff_km2, rel=0.01)


def test_an_inconsistent_reference_is_refused(tmp_path: Path) -> None:
    text = REFERENCE.read_text(encoding="utf-8")
    start = text.index('id = "R2"')
    band = text.index("band = [", start)
    end = text.index("]", band)
    broken = tmp_path / "reference.toml"
    broken.write_text(text[:band] + "band = [1.0, 99.0" + text[end:], encoding="utf-8")
    with pytest.raises(ReferenceFileError, match="R2"):
        load_reference(broken)


# ------------------------------------------------- the command on a synthetic Earth


EARTH_NODES, EARTH_RADIUS_KM = 3000, 6371.0


def synthetic_earth() -> tuple[SphereMesh, B, F64, F64]:
    mesh = build_mesh(EARTH_NODES, EARTH_RADIUS_KM * 1e3, 1)
    lon, lat = np.degrees(mesh.lon), np.degrees(mesh.lat)
    regions = continents(lon, lat)
    land = np.zeros(mesh.size, dtype=bool)
    for m in regions.values():
        land |= m
    land &= np.abs(lat) < 60
    height = np.where(land, np.where(regions["Africa"], 1500.0, 400.0 + 10 * np.abs(lat)), 0.0)
    depth = np.where(land, 0.0, np.where(np.abs(lat) > 40, 150.0, 4000.0 + 20 * np.abs(lon) / 3))
    return mesh, land, height, depth


def write_earth(folder: Path) -> None:
    mesh, land, height, depth = synthetic_earth()
    (folder / "hypsometry").mkdir(parents=True)
    (folder / "continental-slope").mkdir()
    np.savez(folder / "hypsometry/earth.npz", xyz=mesh.xyz, land=land, elevation_m=height,
             area_m2=mesh.area_m2, coast_distance_m=np.zeros(mesh.size),
             ice=np.zeros(mesh.size, dtype=bool), spacing_m=mesh.spacing_m)
    np.savez(folder / "continental-slope/sea.npz", depth_m=depth.astype(np.float32))


def write_build(folder: Path, nodes: int = EARTH_NODES, lift_m: float = 0.0,
                land_override: B | None = None) -> Path:
    mesh = build_mesh(nodes, EARTH_RADIUS_KM * 1e3, 1)
    _, land, height, depth = synthetic_earth() if nodes == EARTH_NODES else (
        None, mesh.xyz[:, 2] > 0, np.full(nodes, 500.0), np.full(nodes, 4000.0))
    if land_override is not None:
        land = land_override
    folder.mkdir(parents=True)
    elevation = np.where(land, height + lift_m, -depth)
    np.savez(folder / "planet.npz", xyz=mesh.xyz, triangles=mesh.triangles.astype(np.int32),
             land=land, elevation_m=elevation.astype(np.float32),
             coast_distance_m=np.zeros(nodes, dtype=np.float32),
             ice_m=np.zeros(nodes, dtype=np.float32))
    manifest = {"world_frame": {"radius_km": EARTH_RADIUS_KM}, "settings": {"seed": 7},
                "algorithms": {"relief": "synthetic"}}
    (folder / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return folder


def toml_table(values: dict[str, float]) -> str:
    return "{ " + ", ".join(f'"{k}" = {v!r}' for k, v in values.items()) + " }"


def write_reference(folder: Path, earth_dir: Path, cutoff_km2: float = 1e6) -> Path:
    """A reference for two gates (land above 1 km, the shelf) on the synthetic Earth,
    with figures computed by the scorecard itself."""
    from benchmarks.planet.scorecard.earth import earth_figures
    from benchmarks.planet.scorecard.reference import Cache, Reference

    mesh = build_mesh(EARTH_NODES, EARTH_RADIUS_KM * 1e3, 1)
    gates = [
        Gate("R2", "Land above 1 km", "relief", GATE, "%", "share_above", {"height_m": 1000.0}, 1),
        Gate("S1", "Shelf", "sea", GATE, "%", "sea_share", {"depth_max_m": 200.0}, 1),
    ]
    land_names = ["Eurasia", "Africa", "North America", "South America"]
    sea_names = ["Atlantic", "Indian", "Pacific"]
    earth: dict[str, object] = {"radius_km": EARTH_RADIUS_KM, "mesh_seed": 1,
                                "large_continents": land_names, "large_oceans": sea_names}
    caches = {"relief": Cache("relief", "hypsometry/earth.npz", "synthetic", "test", "0" * 64),
              "sea": Cache("sea", "continental-slope/sea.npz", "synthetic", "test", "0" * 64)}
    draft = Reference(0.1, cutoff_km2, 0.1, mesh.spacing_m / 1e3, 0.05, 1e-4, 3, [],
                      SETTINGS, earth, caches, gates)
    result = earth_figures(earth_dir, draft, gates)
    blocks = []
    for gate in gates:
        row = result.figures[gate.id]
        large = land_names if gate.land else sea_names
        without = {n: row[f"without {n}"] for n in large}
        lines = [
            "[[gate]]", f'id = "{gate.id}"', f'name = "{gate.name}"', f'group = "{gate.group}"',
            'class = "gate"', 'unit = "%"', "package = 1", f'measure = "{gate.measure}"',
            f"params = {toml_table(gate.params)}", f"earth = {row['Earth']!r}",
            f"without = {toml_table(without)}",
            f"band = {list(band_from(row['Earth'], list(without.values()), 0.1))!r}",
        ]
        if gate.land:
            regions = {n: row[n] for n in large}
            lines += [f"regions = {toml_table(regions)}", "regional_band = "
                      f"{list(band_from(row['Earth'], list(regions.values()), 0.1))!r}"]
        blocks.append("\n".join(lines))
    later = '[[gate]]\nid = "W1"\nname = "Lakes"\ngroup = "water"\nclass = "gate"\npackage = 3'
    text = f"""
[scorecard]
allowance = 0.1
landmass_cutoff_km2 = {cutoff_km2!r}
landmass_warning = 0.1
mesh_spacing_km = {mesh.spacing_m / 1e3!r}
mesh_tolerance = 0.05
drift_tolerance = 1e-4
bound_significant_figures = 3
bounds_measured_on = []

[fields]
{chr(10).join(f"{k} = {v!r}" for k, v in SETTINGS.items())}

[earth]
radius_km = {EARTH_RADIUS_KM!r}
mesh_seed = 1
large_continents = {json.dumps(land_names)}
large_oceans = {json.dumps(sea_names)}
continent_land_Mkm2 = {toml_table(result.continent_land_Mkm2)}
ocean_sea_Mkm2 = {toml_table(result.ocean_sea_Mkm2)}

[caches.relief]
path = "hypsometry/earth.npz"
dataset = "synthetic"
made_by = "test"
sha256 = "{"0" * 64}"

[caches.sea]
path = "continental-slope/sea.npz"
dataset = "synthetic"
made_by = "test"
sha256 = "{"0" * 64}"

{chr(10).join(blocks)}

{later}
"""
    path = folder / "reference.toml"
    path.write_text(text, encoding="utf-8")
    load_reference(path)  # consistent by construction
    return path


@pytest.fixture(scope="module")
def setup(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    root = tmp_path_factory.mktemp("scorecard")
    earth_dir = root / "earth"
    write_earth(earth_dir)
    return earth_dir, write_reference(root, earth_dir)


def score(setup: tuple[Path, Path], *builds: Path, extra: tuple[str, ...] = ()) -> int:
    earth_dir, reference = setup
    return run([*map(str, builds), "--earth", str(earth_dir), "--reference", str(reference),
                *extra])


def test_a_build_like_earth_passes_and_is_recorded(
    setup: tuple[Path, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    build = write_build(tmp_path / "like-earth")
    out = tmp_path / "card.json"
    assert score(setup, build, extra=("--json", str(out))) == 0
    text = capsys.readouterr().out
    assert "Not yet scored" in text and "W1 Lakes" in text
    record = json.loads(out.read_text(encoding="utf-8"))
    gates = {g["id"]: g for g in record["builds"][0]["gates"]}
    assert gates["R2"]["result"] == PASS and gates["W1"]["result"] == NOT_SCORED
    assert record["earth"]["drift"] == [] and record["exit_status"] == 0
    landmasses = record["builds"][0]["landmasses"]
    assert landmasses and all(lm["area_km2"] >= 1e6 for lm in landmasses)
    areas = [lm["area_km2"] for lm in landmasses]
    assert areas == sorted(areas, reverse=True)


def test_a_failing_gate_exits_with_one(setup: tuple[Path, Path], tmp_path: Path) -> None:
    assert score(setup, write_build(tmp_path / "high", lift_m=2000.0)) == 1
    assert score(setup, write_build(tmp_path / "high2", lift_m=2000.0), extra=("--only", "S1")) == 0


def test_inputs_that_cannot_be_scored_exit_with_two(
    setup: tuple[Path, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    coarse = write_build(tmp_path / "coarse", nodes=2000)
    assert score(setup, coarse) == 2
    assert "mean node spacing" in capsys.readouterr().err
    assert score(setup, tmp_path / "missing") == 2
    like = write_build(tmp_path / "like")
    assert run([str(like), "--earth", str(tmp_path / "nowhere"), "--reference",
                str(setup[1])]) == 2
    assert score(setup, like, extra=("--only", "R99")) == 2
    # Earth's caches change under the reference file: the figures drift.
    moved = tmp_path / "moved-earth"
    write_earth(moved)
    relief = moved / "hypsometry/earth.npz"
    with np.load(relief) as z:
        cache = {k: z[k] for k in z.files}
    cache["elevation_m"] = np.where(cache["land"], cache["elevation_m"] + 700.0, 0.0)
    np.savez(relief, **cache)
    capsys.readouterr()
    assert run([str(like), "--earth", str(moved), "--reference", str(setup[1])]) == 2
    assert "no longer give" in capsys.readouterr().err


def test_landmasses_follow_the_cut_off_and_warn_near_it(
    setup: tuple[Path, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    from benchmarks.planet.scorecard.planet import build_figures

    earth_dir, reference = setup
    ref = load_reference(reference)
    mesh = build_mesh(EARTH_NODES, EARTH_RADIUS_KM * 1e3, 1)
    colat = np.degrees(np.pi / 2 - mesh.lat)
    caps = (colat < 25) | (colat > 130)  # two caps: 25 and 50 degrees of radius
    build = write_build(tmp_path / "caps", land_override=caps)
    result = build_figures(build, ref, [])
    sphere = 4 * np.pi * EARTH_RADIUS_KM**2
    expected = [sphere / 2 * (1 - np.cos(np.radians(r))) for r in (50, 25)]
    areas = [lm.area_km2 for lm in result.landmasses]
    assert areas == pytest.approx(expected, rel=0.06)
    assert result.landmasses[1].lat > 80 and result.landmasses[0].lat < -80
    # A cut-off just above the smaller cap leaves one landmass and warns about the other.
    near = write_reference(tmp_path, earth_dir, cutoff_km2=areas[1] * 1.05)
    capsys.readouterr()
    run([str(build), "--earth", str(earth_dir), "--reference", str(near), "--only", "R2"])
    text = capsys.readouterr().out
    assert "L1" in text and "     L2 " not in text
    assert "WARNING: a landmass of" in text
