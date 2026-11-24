# pyright: reportUnknownMemberType=false
"""Natural features of a planet (LW-I6) on a synthetic sphere whose fields are formulas.

The sphere has a radius of 1,000 km. Its continent carries a narrow tongue to the
east, a narrow bridge west to a second land mass with a lake and a volcano, a bay cut
into its north coast, an inland sea joined to the ocean by a narrow channel and two
cones joined by a saddle; three islets lie in a row to the south. Drainage is
steepest descent on the formula heights.
"""

import json
from functools import cache
from hashlib import sha256
from math import radians
from pathlib import Path

import numpy as np
import pytest
from jsonschema import Draft202012Validator
from numpy.typing import NDArray

from map_maker.history.domain.ids import cell_of
from map_maker.terrain.adapters.archives import decode_archive, encode_archive
from map_maker.terrain.adapters.build_identity import canonical_json
from map_maker.terrain.adapters.planet_build import PLANET_BUILD_SCHEMA, PLANET_BUILD_VERSION
from map_maker.terrain.adapters.planet_features import (
    feature_tables,
    features_from_tables,
    read_features,
    write_features,
)
from map_maker.terrain.application.features import planet_features
from map_maker.terrain.domain.features import FAMILIES, PlanetFeatures
from map_maker.terrain.pipeline.feature_extents import (
    CellOwners,
    cell_index,
    cell_parts,
    cells_at,
    cells_of,
    coarsen,
    extent_level,
    face_cells,
    morton,
    ranges_of,
    unmorton,
)
from map_maker.terrain.pipeline.planet_features import (
    FeatureFields,
    FeatureGraph,
    FeatureVolcanoes,
    find_features,
    identity_counters,
    match_features,
    rungs,
)
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh

type F64 = NDArray[np.float64]

ROOT = Path(__file__).resolve().parents[1]
RADIUS_M = 1_000e3


def _xyz(lon: float, lat: float) -> F64:
    lo, la = radians(lon), radians(lat)
    return np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])


def _toward(a: F64, b: F64, distance_m: float) -> F64:
    """The point ``distance_m`` from ``a`` along the great circle towards ``b``."""
    axis = b - (b @ a) * a
    axis /= np.linalg.norm(axis)
    angle = distance_m / RADIUS_M
    return np.cos(angle) * a + np.sin(angle) * axis


def _distance(xyz: F64, point: F64) -> F64:
    return RADIUS_M * np.arccos(np.clip(xyz @ point, -1.0, 1.0))


def _capsule(xyz: F64, a: F64, b: F64, start_m: float, end_m: float) -> F64:
    """Distance to the arc from ``start_m`` to ``end_m`` along the great circle a -> b."""
    steps = np.arange(start_m, end_m + 1.0, 5e3)
    return np.min([_distance(xyz, _toward(a, b, s)) for s in steps], axis=0)


CENTRE = _xyz(0, 0)
EAST, WEST, NORTH = _xyz(90, 0), _xyz(-90, 0), _xyz(0, 90)
SECOND = _toward(CENTRE, WEST, 1_480e3)
INLAND = _xyz(15, -15)
CONES = (_xyz(-20, 10), _xyz(-5.7, 10))
LAKE = SECOND
VOLCANO = _xyz(-84.8, 12)
ISLETS = tuple(_xyz(lon, -64.0) for lon in (-22.2, 0.0, 22.2))


def world(nodes: int, noise_m: float = 0.0) -> tuple[SphereMesh, FeatureFields]:
    mesh = build_mesh(nodes, RADIUS_M, 20261119)
    xyz = mesh.xyz
    continent = _distance(xyz, CENTRE) <= 800e3
    tongue = _capsule(xyz, CENTRE, EAST, 700e3, 1_200e3) <= 60e3
    bridge = _capsule(xyz, CENTRE, WEST, 750e3, 1_150e3) <= 50e3
    second = _distance(xyz, SECOND) <= 350e3
    bay = _capsule(xyz, CENTRE, NORTH, 500e3, 900e3) <= 60e3
    inland = (_distance(xyz, INLAND) <= 220e3) | (
        _capsule(xyz, CENTRE, INLAND, 560e3, 860e3) <= 35e3
    )
    islets = np.min([_distance(xyz, p) for p in ISLETS], axis=0) <= 45e3
    land = ((continent | tongue | bridge | second) & ~bay & ~inland) | islets
    coast = coast_distance(mesh, land)
    cones = np.max([
        top * np.maximum(0.0, 1 - _distance(xyz, c) / 200e3)
        for top, c in zip((4_000.0, 3_500.0), CONES, strict=True)
    ], axis=0)
    elevation = np.where(land, 30 + 0.35e-3 * coast + cones, -(50 + 1e-3 * coast))
    lake_nodes = land & (_distance(xyz, LAKE) <= 70e3)
    lake = np.where(lake_nodes, 0, -1).astype(np.int64)
    elevation[lake_nodes] = 80.0
    surface = np.where(lake_nodes, 120.0, np.maximum(elevation, 0.0))
    if noise_m:
        key = np.round((xyz + 1) * 1e6).astype(np.int64)
        noise = ((key[:, 0] * 7919 + key[:, 1] * 104729 + key[:, 2]) % 2001) / 1000.0 - 1.0
        elevation = elevation + noise_m * noise
        surface = surface + noise_m * noise
    receiver, drained = _drainage(mesh, land, np.where(lake_nodes, surface, elevation))
    volcanoes = FeatureVolcanoes(
        VOLCANO[None, :], np.array([1_600.0]), np.array([1_750.0]), np.array([30e3]),
        np.array([1]), np.array([False]), np.array([False]),
    )
    fields = FeatureFields(
        land=land, elevation_m=elevation, water_surface_m=surface, lake=lake,
        lake_closed=np.array([False]), coast_distance_m=coast, receiver=receiver,
        contributing_area_m2=drained, volcanoes=volcanoes,
    )
    return mesh, fields


def _drainage(
    mesh: SphereMesh, land: NDArray[np.bool_], h: F64
) -> tuple[NDArray[np.int64], F64]:
    """Steepest descent: each land node drains to its steepest lower neighbour."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    drop = (h[src] - h[mesh.nbr]) / mesh.length_m
    receiver = np.arange(mesh.size)
    order = np.argsort(drop, kind="stable")
    receiver[src[order]] = mesh.nbr[order]  # the steepest is written last
    best = np.zeros(mesh.size)
    np.maximum.at(best, src, drop)
    receiver[best <= 0] = np.flatnonzero(best <= 0)
    receiver[~land] = -1
    area = np.where(land, mesh.area_m2, 0.0)
    for v in np.argsort(-h, kind="stable").tolist():
        r = int(receiver[v])
        if land[v] and r >= 0 and r != v:
            area[r] += area[v]
    return receiver, area


@cache
def found(nodes: int, noise_m: float = 0.0) -> PlanetFeatures:
    mesh, fields = world(nodes, noise_m)
    return find_features(FeatureGraph.of_mesh(mesh), fields)


def _one(features: PlanetFeatures, family: str, sub_kind: str, near: F64, within_m: float) -> int:
    """The one feature of a family and sub-kind anchored within ``within_m`` of ``near``."""
    hits = [
        k for k, x in enumerate(features.features)
        if x.family == family and x.sub_kind == sub_kind
        and _distance(x.anchor_xyz[None, :], near)[0] <= within_m
    ]
    assert len(hits) == 1, (family, sub_kind, hits)
    return hits[0]


# Cells and extents


def test_cells_and_morton_numbers_go_both_ways() -> None:
    rng = np.random.default_rng(5)
    level = 10
    i, j = rng.integers(0, 2**level, 500), rng.integers(0, 2**level, 500)
    assert np.array_equal(np.stack(unmorton(morton(i, j, level), level)), np.stack((i, j)))
    face = rng.integers(0, 6, 500)
    index = cell_index(face, i, j, level)
    assert np.array_equal(np.stack(cell_parts(index, level)), np.stack((face, i, j)))
    # Bit 2k + 1 is bit k of i; a quadtree block is one run of indices.
    assert morton(np.array([1]), np.array([0]), 1)[0] == 2
    assert morton(np.array([0]), np.array([1]), 1)[0] == 1
    block = cell_index(np.zeros(4, np.int64), np.array([2, 2, 3, 3]), np.array([2, 3, 2, 3]), 2)
    assert np.array_equal(np.sort(block), np.arange(block.min(), block.min() + 4))


def test_anchor_cells_are_the_cells_of_history_identities() -> None:
    rng = np.random.default_rng(11)
    xyz = rng.normal(size=(300, 3))
    xyz /= np.linalg.norm(xyz, axis=1, keepdims=True)
    face, i, j = face_cells(xyz, 12)
    lon = np.degrees(np.arctan2(xyz[:, 1], xyz[:, 0]))
    lat = np.degrees(np.arcsin(xyz[:, 2]))
    for q in range(len(xyz)):
        cell = cell_of(float(lon[q]), float(lat[q]))
        assert (cell.face, cell.i, cell.j) == (face[q], i[q], j[q])


def test_extent_ranges_coarsen_to_the_cells_that_hold_them() -> None:
    rng = np.random.default_rng(3)
    cells = np.unique(rng.integers(0, 6 * 4**8, 4_000))
    ranges = ranges_of(cells)
    assert np.array_equal(cells_of(ranges), cells)
    assert np.all(ranges[1:, 0] > ranges[:-1, 1])  # sorted and apart
    coarse = coarsen(ranges, 8, 6)
    assert np.array_equal(cells_of(coarse), np.unique(cells >> 4))
    xyz = rng.normal(size=(50, 3))
    xyz /= np.linalg.norm(xyz, axis=1, keepdims=True)
    assert np.array_equal(cells_at(xyz, 6), cells_at(xyz, 8) >> 4)


def test_extent_levels_and_rungs_follow_the_mesh_spacing() -> None:
    radius = 6_000e3
    for nodes, level, ladder in (
        (200_000, 8, (200e3, 400e3)),
        (800_000, 9, (100e3, 200e3, 400e3)),
        (3_200_000, 10, (50e3, 100e3, 200e3, 400e3)),
    ):
        spacing = float(np.sqrt(4 * np.pi * radius**2 / nodes))
        assert extent_level(radius, spacing) == level
        assert rungs(spacing) == ladder
    assert rungs(found(20_000).spacing_m) == (100e3, 200e3, 400e3)
    assert found(20_000).extent_level == 7


def test_the_graph_of_triangles_is_the_meshs() -> None:
    mesh = build_mesh(3_000, RADIUS_M, 4)
    lean = FeatureGraph.of_triangles(mesh.xyz, mesh.triangles[:, ::-1].copy(), RADIUS_M)
    full = FeatureGraph.of_mesh(mesh)
    for name in ("ptr", "nbr"):
        assert np.array_equal(getattr(lean, name), getattr(full, name))
    np.testing.assert_allclose(lean.length_m, full.length_m, rtol=1e-12)
    np.testing.assert_allclose(lean.area_m2, full.area_m2, rtol=1e-12)


# The synthetic world


def test_the_synthetic_world_gives_its_features() -> None:
    features = found(20_000)
    rows = features.features
    oceans = [k for k, x in enumerate(rows) if x.family == "sea" and x.parent < 0]
    assert len(oceans) == 1 and rows[oceans[0]].sub_kind == "ocean"
    sea = _one(features, "sea", "sea", INLAND, 220e3)
    assert rows[sea].parent == oceans[0]
    straits = [k for k, x in enumerate(rows) if x.family == "strait" and x.parent == sea]
    assert len(straits) == 1
    channel = _capsule(rows[straits[0]].anchor_xyz[None, :], CENTRE, INLAND, 560e3, 860e3)
    assert channel[0] <= 35e3 + features.spacing_m
    _one(features, "bay", "bay", _toward(CENTRE, NORTH, 500e3), 120e3)  # its head
    # The tongue, and at the widest rung the east of the continent it ends, share its tip.
    tip = _toward(CENTRE, EAST, 1_200e3)
    tongue, *wider = sorted(
        (k for k, x in enumerate(rows)
         if x.family == "peninsula" and _distance(x.anchor_xyz[None, :], tip)[0] <= 60e3),
        key=lambda k: rows[k].area_km2,
    )
    assert rows[tongue].tip == rows[tongue].anchor and rows[tongue].width_m <= 400e3
    assert [rows[tongue].parent] == wider and rows[wider[0]].counter != rows[tongue].counter
    _one(features, "isthmus", "isthmus", _toward(CENTRE, WEST, 950e3), 200e3)
    archipelago = _one(features, "archipelago", "archipelago", ISLETS[1], 300e3)
    islets = [k for k, x in enumerate(rows) if x.family == "island" and x.parent == archipelago]
    assert len(islets) == 3
    high = _one(features, "peak", "peak", CONES[0], 2 * features.spacing_m)
    low = _one(features, "peak", "peak", CONES[1], 2 * features.spacing_m)
    passes = [x for x in rows if x.family == "pass"]
    assert len(passes) == 1
    saddle = passes[0]
    assert saddle.saddle_depth_m == rows[low].prominence_m
    assert saddle.summit_m + saddle.saddle_depth_m == pytest.approx(rows[low].summit_m)
    between = _distance(saddle.anchor_xyz[None, :], CONES[0]) + _distance(
        saddle.anchor_xyz[None, :], CONES[1]
    )
    assert between[0] <= 250e3 + 2 * features.spacing_m
    assert rows[saddle.parent].family == "range"
    assert rows[high].prominence_m > rows[low].prominence_m >= 300
    _one(features, "lake", "lake", LAKE, 70e3)
    volcano = _one(features, "peak", "volcano", VOLCANO, 1.0)
    assert np.allclose(rows[volcano].anchor_xyz, VOLCANO)


def test_the_landform_level_tiles_the_continent() -> None:
    _, fields = world(20_000)
    features = found(20_000)
    continent = [
        k for k, x in enumerate(features.features)
        if x.family == "island" and _distance(x.anchor_xyz[None, :], CENTRE)[0] < 800e3
    ]
    assert len(continent) == 1
    tile = features.members["landform"]
    land = fields.land & (features.members["island"] == continent[0])
    assert land.sum() > 1_000
    assert np.all(tile[land] >= 0)
    families = {features.features[int(k)].family for k in np.unique(tile[land])}
    assert families <= {"landform", "range", "ice"}


def test_children_lie_inside_their_parents() -> None:
    mesh, _ = world(20_000)
    features = found(20_000)
    owners = CellOwners.of(mesh.xyz, features.extent_level)
    checked = 0
    for x in features.features:
        if x.parent < 0 or x.family in ("sea", "strait"):
            continue
        parent = features.features[x.parent]
        extent = owners.extent(np.array([x.anchor])) if x.point else x.extent
        assert set(cells_of(extent).tolist()) <= set(cells_of(parent.extent).tolist()), (
            x.family, parent.family
        )
        assert x.depth == parent.depth + 1
        checked += 1
    assert checked >= 10


def test_two_meshes_of_one_world_pair_every_large_area() -> None:
    old, new = found(20_000), found(80_000)
    match = match_features(old, new)
    node_km2 = 4 * np.pi * RADIUS_M**2 / old.nodes / 1e6
    large = [
        k for k, x in enumerate(old.features) if not x.point and x.area_km2 >= 50 * node_km2
    ]
    assert len(large) >= 15
    unpaired = set(match.old_unpaired)
    assert not [old.features[k].family for k in large if k in unpaired]
    for pair in match.pairs:
        assert old.features[pair.old].family == new.features[pair.new].family
    assert len({p.new for p in match.pairs}) == len(match.pairs)


def test_height_noise_of_a_metre_keeps_every_identity() -> None:
    def identities(features: PlanetFeatures) -> list[tuple[str, tuple[int, int, int], int]]:
        return sorted((x.family, x.cell, x.counter) for x in features.features)

    assert identities(found(20_000, 1.0)) == identities(found(20_000))
    assert len(set(identities(found(20_000)))) == len(found(20_000).features)


def test_counters_count_parent_first_then_by_hash() -> None:
    cell = (2, 100, 200)
    assert identity_counters([
        ("range", cell, 1, 5), ("range", cell, 0, 9), ("peak", cell, 2, 1),
        ("range", cell, 1, 3), ("range", (2, 100, 201), 0, 1),
    ]) == [2, 0, 0, 1, 0]
    # On the synthetic world the higher cone is the summit of a system and of its range.
    rows = found(20_000).features
    system = next(x for x in rows if x.family == "range" and x.sub_kind == "system")
    own = [x for x in rows if x.family == "range" and x.cell == system.cell]
    assert sorted((x.depth, x.counter) for x in own) == [(0, 0), (1, 1)]


def test_the_root_ocean_is_kept_on_a_world_of_one_ocean() -> None:
    mesh = build_mesh(20_000, RADIUS_M, 20261119)
    land = _distance(mesh.xyz, CENTRE) <= 800e3
    coast = coast_distance(mesh, land)
    elevation = np.where(land, 30 + 0.35e-3 * coast, -(50 + 1e-3 * coast))
    fields = FeatureFields(
        land=land, elevation_m=elevation, water_surface_m=np.maximum(elevation, 0.0),
        lake=np.full(mesh.size, -1), lake_closed=np.zeros(0, bool), coast_distance_m=coast,
    )
    features = find_features(FeatureGraph.of_mesh(mesh), fields)
    seas = [x for x in features.features if x.family == "sea"]
    assert [(x.sub_kind, x.parent) for x in seas] == [("ocean", -1)]
    assert not [x for x in features.features if x.family in ("pass", "forest", "desert")]


# Storage


def test_features_survive_their_tables_and_archive() -> None:
    features = found(20_000)
    data = encode_archive(feature_tables(features))
    back = features_from_tables(decode_archive(data, "test"), "test")
    assert (back.radius_m, back.spacing_m, back.nodes, back.extent_level) == (
        features.radius_m, features.spacing_m, features.nodes, features.extent_level
    )
    assert len(back.features) == len(features.features)
    for a, b in zip(features.features, back.features, strict=True):
        assert np.array_equal(a.extent, b.extent)
        assert np.array_equal(a.spine, b.spine)
        for name in ("family", "sub_kind", "anchor", "cell", "counter", "parent", "depth",
                     "point", "label", "tip", "active"):
            assert getattr(a, name) == getattr(b, name)
        for name in ("size_km2", "summit_m", "width_m", "depth_m", "spine_m"):
            np.testing.assert_equal(getattr(a, name), getattr(b, name))
    for family in FAMILIES:
        assert np.array_equal(features.members[family], back.members[family])
    assert encode_archive(feature_tables(back)) == data


def test_two_runs_give_equal_bytes() -> None:
    mesh, fields = world(20_000)
    again = find_features(FeatureGraph.of_mesh(mesh), fields)
    assert encode_archive(feature_tables(again)) == encode_archive(feature_tables(found(20_000)))


def _planet_build(folder: Path, nodes: int) -> str:
    """A planet build holding just what the finder reads, with a valid manifest."""
    mesh, fields = world(nodes)
    folder.mkdir()
    assert fields.receiver is not None and fields.contributing_area_m2 is not None
    assert fields.volcanoes is not None
    np.savez(
        folder / "planet.npz", xyz=mesh.xyz, triangles=mesh.triangles.astype(np.int32),
        land=fields.land, elevation_m=fields.elevation_m.astype(np.float32),
        water_surface_m=fields.water_surface_m.astype(np.float32),
        lake=fields.lake.astype(np.int32), lake_endorheic=fields.lake_closed,
        coast_distance_m=fields.coast_distance_m.astype(np.float32),
        receiver=fields.receiver.astype(np.int32),
        contributing_area_m2=fields.contributing_area_m2,
        volcano_xyz=fields.volcanoes.xyz, volcano_height_m=fields.volcanoes.height_m,
        volcano_summit_m=fields.volcanoes.summit_m, volcano_radius_m=fields.volcanoes.radius_m,
        volcano_kind=fields.volcanoes.kind.astype(np.int8),
        volcano_emergent=fields.volcanoes.emergent, volcano_active=fields.volcanoes.active,
    )
    manifest: dict[str, object] = {
        "schema": PLANET_BUILD_SCHEMA,
        "version": PLANET_BUILD_VERSION,
        "world_frame": {"radius_km": RADIUS_M / 1000},
        "settings": {"climate": {"lapse_c_per_km": 6.5}},
        "outputs": {
            "planet.npz": {"sha256": sha256((folder / "planet.npz").read_bytes()).hexdigest()}
        },
    }
    manifest["build_sha256"] = sha256(canonical_json(manifest)).hexdigest()
    (folder / "manifest.json").write_bytes(canonical_json(manifest))
    return str(manifest["build_sha256"])


def test_a_features_folder_beside_a_planet_build(tmp_path: Path) -> None:
    planet = tmp_path / "planet"
    planet_sha256 = _planet_build(planet, 20_000)
    result = planet_features(planet)
    assert not result.reused and result.folder == tmp_path / "planet.features"
    manifest = json.loads((result.folder / "manifest.json").read_text(encoding="utf-8"))
    schema = json.loads(
        (ROOT / "schemas/world/planet-features-v1.schema.json").read_text(encoding="utf-8")
    )
    Draft202012Validator.check_schema(schema)
    Draft202012Validator(schema).validate(manifest)
    assert manifest["planet_sha256"] == planet_sha256
    assert sorted(p.name for p in result.folder.iterdir()) == ["features.npz", "manifest.json"]
    # The build's float32 fields find what the formula fields find.
    rows = [(x.family, x.cell, x.counter) for x in result.features.features]
    assert rows == [(x.family, x.cell, x.counter) for x in found(20_000).features]
    again = planet_features(planet / "manifest.json")
    assert again.reused and len(again.features.features) == len(result.features.features)
    # Another planet's folder, or an unfinished one, is refused and left alone.
    other = tmp_path / "other"
    _planet_build(other, 2_000)
    with pytest.raises(ValueError, match="another planet build"):
        planet_features(other, result.folder)
    unfinished = tmp_path / "unfinished"
    unfinished.mkdir()
    with pytest.raises(ValueError, match="not a complete"):
        planet_features(planet, unfinished)
    with pytest.raises(FileExistsError):
        write_features(result.folder, planet_sha256, result.features)
    data = bytearray((result.folder / "features.npz").read_bytes())
    data[-30] ^= 1
    (result.folder / "features.npz").write_bytes(bytes(data))
    with pytest.raises(ValueError, match="missing or changed"):
        read_features(result.folder)
