"""An explicit coast proposal, its mesh invariants and the new map it writes."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import Point, Polygon, box

from map_maker.cli import main
from map_maker.terrain.adapters.coast_step import CoastSource, coast_svg, read_coast_source
from map_maker.terrain.adapters.planet_build import FORMER_ICE
from map_maker.terrain.adapters.world_geology import read_geology, write_geology
from map_maker.terrain.adapters.world_project import read_world_project
from map_maker.terrain.adapters.world_svg import drawn_coast_detail_km, parse_world_svg
from map_maker.terrain.application.coast import preview_coast, save_coast
from map_maker.terrain.application.planet import build_planet
from map_maker.terrain.application.world import propose_group_assignments, save_world
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.domain.world import WorldFrame, WorldProject
from map_maker.terrain.domain.world_geology import (
    ContinentGeology,
    GeologyProfile,
    WorldGeologyRecipe,
    blank_geology,
)
from map_maker.terrain.domain.world_structures import DrawnRiver
from map_maker.terrain.pipeline.coast_islands import (
    LARGEST_KM2,
    VOLCANO_KM,
    island_sizes,
    long_islands,
    make_islands,
)
from map_maker.terrain.pipeline.coast_islands import SMALLEST_KM2 as SMALLEST_ISLAND_KM2
from map_maker.terrain.pipeline.coast_rivers import inlet_mouths, inlet_rivers, main_stems
from map_maker.terrain.pipeline.coast_spurs import (
    COVES,
    HEADLANDS,
    OPEN_KM,
    SMALLEST_KM2,
    SpurKind,
    make_spurs,
    spur_sizes,
)
from map_maker.terrain.pipeline.coast_step import CoastInput, CoastSettings, improve_coast
from map_maker.terrain.pipeline.control import CancellationToken, GenerationCancelled
from map_maker.terrain.pipeline.planet_courses import place_courses, resolve_courses
from map_maker.terrain.pipeline.planet_forcing import coast_distance, land_on_mesh, node_source_xy
from map_maker.terrain.pipeline.planet_mesh import F64, B, build_mesh
from map_maker.terrain.pipeline.planet_poles import planet_world
from map_maker.terrain.pipeline.planet_sea_features import mesh_components
from map_maker.terrain.pipeline.world import prepare_world_map

SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 360 180">
<g id="West"><path d="M75 41H180V139H75Z"/></g>
<g id="East"><path d="M180 41H287V139H180Z"/></g></svg>"""


def project(svg: str) -> WorldProject:
    source = parse_world_svg(svg, "test.svg")
    assert not [f.description for f in source.features if f.issue]
    return WorldProject(
        "Shore",
        source,
        WorldFrame(source.suggested_bounds, 550.0, 27.0),
        *propose_group_assignments(source),
        drawn_coast_detail_km(svg),
    )


@pytest.fixture(scope="module")
def coast() -> CoastInput:
    mesh = build_mesh(16000, 550e3, 73)
    land = land_on_mesh(prepare_world_map(project(SVG)), mesh)
    # A river at each coastal node, with interior drainage left closed.
    receiver = np.full(mesh.size, -1, np.int64)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    edge = land[src] & ~land[mesh.nbr]
    receiver[src[edge]] = mesh.nbr[edge]
    return CoastInput(
        mesh,
        land,
        receiver,
        np.full(mesh.size, 2e9),
        coast_distance(mesh, land) / 1000,
        mesh.xyz[:, 2] > 0.4,
        17,
    )


def test_coast_strength_and_switches(coast: CoastInput) -> None:
    initial = coast.land.copy()
    for strength in (-0.1, 2.1, float("nan")):
        with pytest.raises(ValueError, match="strength"):
            CoastSettings(strength)
    for settings in (CoastSettings(0), CoastSettings(2, False, False, headlands=False)):
        same = improve_coast(coast, settings)
        assert np.array_equal(same.land, initial)
        assert same.after_km == same.before_km
    one = improve_coast(coast, CoastSettings())
    two = improve_coast(coast, CoastSettings(2))
    assert 0 < one.drowned_km2 < two.drowned_km2
    assert 0 < one.raised_km2 < two.raised_km2
    assert not np.any((initial != one.land) & (two.land == initial))
    bays = improve_coast(coast, CoastSettings(2, islands=False, headlands=False))
    islands = improve_coast(coast, CoastSettings(2, inlets=False, headlands=False))
    spurs = improve_coast(coast, CoastSettings(2, inlets=False, islands=False))
    assert bays.raised_km2 == islands.drowned_km2 == 0.0
    assert spurs.raised_km2 > 0 and spurs.drowned_km2 > 0
    raised = (islands.land | spurs.land) & ~initial
    assert np.array_equal((bays.land & spurs.land) | raised, two.land)
    assert np.array_equal(coast.land, initial)
    assert np.array_equal(one.land, improve_coast(coast, CoastSettings()).land)
    assert not np.array_equal(
        one.land, improve_coast(replace(coast, master_seed=19), CoastSettings()).land
    )
    closed = replace(coast, receiver=np.full_like(coast.receiver, -1), former_ice=None)
    assert improve_coast(closed, CoastSettings(2, True, False, headlands=False)).drowned_km2 == 0.0


def test_islands_stand_alone_in_one_order_and_only_grow_in_number() -> None:
    mesh = build_mesh(40000, 1500e3, 73)  # nodes of 707 km2, 28 km apart
    pole = np.array([0.0, 0.0, 1.0])
    land = mesh.xyz @ pole > np.cos(0.8)
    volcanic = np.zeros(mesh.size, dtype=bool)
    volcanic[np.argmin(np.linalg.norm(mesh.xyz - [np.sin(0.9), 0, np.cos(0.9)], axis=1))] = True
    apart = np.linalg.norm(mesh.xyz - mesh.xyz[volcanic], axis=1) * 1500 < VOLCANO_KM

    def made(line_km: float, strength: float, land: B = land, plain: float = 1.0) -> B:
        labels = mesh_components(mesh, land)
        areas = np.bincount(labels[land], weights=mesh.area_m2[land]) / 1e6
        return make_islands(
            mesh, land, labels, areas, line_km, np.full(mesh.size, plain), volcanic, strength, 5
        )

    shore = np.logical_or.reduceat(land[mesh.nbr], mesh.ptr[:-1])
    one, two = made(40_000, 1), made(40_000, 2)
    assert np.array_equal(one, made(40_000, 1))
    assert one.any() and not np.any(one & ~two)
    for new in (one, two):
        assert not np.any(new & (land | shore | apart))
    # Each island is a body of its own, of two nodes or more, within its size law.
    parts = mesh_components(mesh, two)
    count, held = np.bincount(parts[two]), np.bincount(parts[two], weights=mesh.area_m2[two]) / 1e6
    assert np.count_nonzero(count) > len(np.unique(mesh_components(mesh, one)[one]))
    assert count[count > 0].min() >= 2
    assert held.max() < LARGEST_KM2 + mesh.area_m2.max() / 1e6

    # Its islands as drawn land take their places; a detailed shore gains only above 1.
    rest = made(40_000, 1, land | one)
    assert rest.sum() < one.sum()
    assert not made(40_000, 1, plain=0.0).any()
    assert made(40_000, 2, plain=0.0).any()
    assert not made(0, 2).any()


def test_island_sizes_follow_the_law_from_the_first() -> None:
    sizes = island_sizes(4000, 0.3)
    assert sizes.min() >= SMALLEST_ISLAND_KM2
    assert sizes.max() <= LARGEST_KM2
    whole = float(np.mean(sizes >= 2000))
    assert np.log(1 / whole) / np.log(2000 / 150) == pytest.approx(0.64, abs=0.01)
    assert np.mean(sizes[:60] >= 2000) == pytest.approx(whole, abs=0.03)


def test_headlands_hang_on_the_shore_and_coves_leave_them_there() -> None:
    mesh = build_mesh(60000, 1000e3, 73)  # nodes of 209 km2, 16 km apart
    x, y = mesh.xyz[:, 0], mesh.xyz[:, 1]
    strait = np.abs(np.arcsin(x)) * 1000 < OPEN_KM  # two nodes of water
    land = (mesh.xyz[:, 2] > 0) & ~strait
    share = np.where(land, 0.7, 0.3)
    closed = y > 0.5

    def made(kind: SpurKind, side: B, share: F64, closed: B, wanted: float) -> tuple[B, B]:
        want = np.full(mesh.size, wanted)
        return make_spurs(mesh, side, share, closed, 9000.0, want, kind, 5)

    one, feet = made(HEADLANDS, land, share, closed, 1.0)
    two, same_feet = made(HEADLANDS, land, share, closed, 2.0)
    assert np.array_equal(one, made(HEADLANDS, land, share, closed, 1.0)[0])
    assert np.array_equal(feet, same_feet) and not np.any(feet & ~land)
    assert one.any() and not np.any(one & ~two) and two.sum() > 1.5 * one.sum()
    assert not np.any(two & (land | closed))
    joined = mesh_components(mesh, land | two)  # the strait stays open
    assert len(np.unique(joined[land])) == len(np.unique(mesh_components(mesh, land)[land])) == 2
    assert not made(HEADLANDS, land, share, closed, 0.0)[0].any()

    coves, _ = made(COVES, ~land, 1 - share, feet, 2.0)
    assert coves.any() and not np.any(coves & (~land | feet))
    # Every headland touches land that is still there.
    after = land & ~coves
    parts = mesh_components(mesh, two)
    touches = np.logical_or.reduceat(after[mesh.nbr], mesh.ptr[:-1])
    assert set(np.unique(parts[two])) == set(np.unique(parts[two & touches]))


def test_spur_sizes_follow_the_law_from_the_first() -> None:
    sizes = spur_sizes(4000, 0.3, 4000.0)
    assert sizes.min() >= SMALLEST_KM2 and sizes.max() <= 4000.0
    assert spur_sizes(4000, 0.3, 1000.0).max() <= 1000.0
    # Earth has 2.29 headlands above 300 km2 for each 0.305 above 1,000.
    assert np.mean(sizes > 1000) / np.mean(sizes > 300) == pytest.approx(0.305 / 2.297, abs=0.02)
    assert np.mean(sizes[:60] > 300) == pytest.approx(float(np.mean(sizes > 300)), abs=0.03)


def test_long_drawn_islands_can_start_a_chain() -> None:
    mesh = build_mesh(40000, 1500e3, 73)
    middle = np.array([1.0, 0.0, 0.0])
    x, y = mesh.xyz[:, 1] * 1500, mesh.xyz[:, 2] * 1500
    front = mesh.xyz[:, 0] > 0
    long = front & (np.hypot(x / 50, (y - 300) / 180) < 1)
    round_one = front & (np.hypot(x - 400, y) < 90)
    land = long | round_one
    labels = mesh_components(mesh, land)
    areas = np.bincount(labels[land], weights=mesh.area_m2[land]) / 1e6
    found = long_islands(mesh, labels, areas)
    assert len(found) == 1
    at, axis = found[0]
    assert at @ middle > 0.95 and at[2] * 1500 == pytest.approx(300, abs=20)
    assert abs(axis[2]) > 0.95


def test_new_source_keeps_owners_crosses_seam_and_lists_conflicts(coast: CoastInput) -> None:
    drawn = project(SVG)
    x, y = node_source_xy(drawn.frame, coast.mesh)
    mouth = int(np.flatnonzero(coast.receiver >= 0)[0])
    source = CoastSource(drawn, coast, (("Estuary", Point(x[mouth], y[mouth])),))
    land = coast.land.copy()
    land[mouth] = False
    # Islands in mid-ocean and straddling the cut of a rotated map.
    land[(np.minimum(x, 360 - x) < 5) & (np.abs(y - 90) < 6)] = True
    land[(np.abs(x - 40) < 5) & (np.abs(y - 90) < 6)] = True
    text, conflicts = coast_svg(source, land, CoastSettings())
    assert conflicts == ("Estuary",)
    imported = project(text)
    assert imported.coast_detail_km == pytest.approx(coast.mesh.spacing_m / 1000, rel=1e-5)
    assert {c.name for c in imported.continents} == {"West", "East"}
    assert any(a.role == "island" for a in imported.assignments)
    assert np.array_equal(land_on_mesh(prepare_world_map(imported), coast.mesh), land)
    assert coast_svg(source, land, CoastSettings())[0] == text


def test_inlet_sliver_below_svg_precision_does_not_break_import(
    coast: CoastInput, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A cut on the export grid just misses the drawn western edge. The thin
    # strip left behind rounds to a line, so it cannot be a separate path.
    drawn = project(SVG.replace("75", "74.9999999"))
    patches = iter((box(75, 40, 76, 140), Polygon()))

    def patch_on_grid(*args: object) -> Polygon:
        return next(patches)

    monkeypatch.setattr("map_maker.terrain.adapters.coast_step._patch", patch_on_grid)
    land = coast.land.copy()
    land[np.flatnonzero(land)[0]] = False
    text, _ = coast_svg(CoastSource(drawn, coast, ()), land, CoastSettings())
    imported = project(text)
    assert len(imported.source.features) == 2
    assert {c.name for c in imported.continents} == {"West", "East"}


def with_rivers(coast: CoastInput) -> CoastInput:
    """Every land node drains to its neighbour nearest the sea."""
    mesh, km = coast.mesh, np.where(coast.land, coast.coast_km, 0.0)
    receiver = np.full(mesh.size, -1, np.int64)
    area = mesh.area_m2.copy()
    for node in np.flatnonzero(coast.land)[np.argsort(-km[coast.land], kind="stable")]:
        around = mesh.nbr[mesh.ptr[node] : mesh.ptr[node + 1]]
        down = around[np.argmin(km[around])]
        if km[down] < km[node]:
            receiver[node] = down
            area[down] += area[node]
    return replace(coast, receiver=receiver, drainage_m2=area)


def test_rivers_of_inlets_become_drawn_rivers_the_next_build_holds(coast: CoastInput) -> None:
    data = with_rivers(coast)
    mesh = data.mesh
    land = data.land.copy()
    for mouth in np.flatnonzero(
        data.land & ~data.land[np.maximum(data.receiver, 0)] & (data.drainage_m2 > 2e10)
    ):
        land[mouth] = False
    mouths = inlet_mouths(data, land)
    assert len(mouths) > 3 and np.all(np.diff(data.drainage_m2[mouths]) <= 0)
    stems = main_stems(data, land, [], 100)
    assert 1 < len(stems) <= len(mouths)
    for stem in stems:
        # Each follows the finished planet's river down to its inlet, on the new land.
        assert np.array_equal(data.receiver[stem[:-1]], stem[1:])
        assert land[stem[:-1]].all() and data.land[stem[-1]] and not land[stem[-1]]
    assert len(main_stems(data, land, [], 1)) == 1

    imported = project(coast_svg(CoastSource(project(SVG), data, ()), land, CoastSettings())[0])
    world = planet_world(prepare_world_map(imported), 0)
    rivers = inlet_rivers(data, world, land, (), 100)
    assert len(rivers) == len(stems)
    drawn = resolve_courses(world, replace(blank_geology(imported), rivers=rivers))
    placed = place_courses(drawn, mesh, land, coast_distance(mesh, land))
    assert all(placed.courses.enforced)
    for path, stem in zip(placed.courses.paths, stems, strict=True):
        # The drawn shore lies between two nodes, so the sea node may be the one beside.
        assert path[-1] in (stem[-1], *mesh.nbr[mesh.ptr[stem[-1]] : mesh.ptr[stem[-1] + 1]])

    # A river the author drew keeps its place and name; no inlet river runs beside it.
    own = replace(rivers[0], name="inlet RIVER 2")
    others = inlet_rivers(data, world, land, (own,), 100)
    assert len(others) == len(rivers) - 1
    assert not {r.name.casefold() for r in others} & {own.name.casefold()}
    assert not {r.id for r in others} & {own.id}
    resolve_courses(world, replace(blank_geology(imported), rivers=(own, *others)))


def test_verified_build_preview_and_exclusive_save(tmp_path: Path) -> None:
    path, build = tmp_path / "source.world.json", tmp_path / "build"
    drawn = project(SVG)
    save_world(drawn, path)
    west = next(c.id for c in drawn.continents if c.name == "West")
    old = GeologyProfile(setting="stable-interior")
    recipe = WorldGeologyRecipe(
        drawn,
        tuple(
            ContinentGeology(c.id, old if c.id == west else GeologyProfile())
            for c in drawn.continents
        ),
        rivers=(DrawnRiver("river-own", "Own", ((150.0, 90.0), (60.0, 90.0))),),
    )
    write_geology(recipe, tmp_path / "source.geology.json", None)
    build_planet(
        path,
        build,
        tmp_path / "source.geology.json",
        settings=PlanetSettings(
            nodes=4000, duration_myr=2.0, climate_passes=1, calibration_iterations=0
        ),
        width=256,
        maps=["relief"],
    )
    source = read_coast_source(build)
    assert source.data.former_ice is not None
    assert source.data.former_ice.shape == source.data.land.shape
    token = CancellationToken()
    token.cancel()
    with pytest.raises(GenerationCancelled):
        preview_coast(build, CoastSettings(), cancellation=token)
    preview = preview_coast(build, CoastSettings(2))
    assert preview.svg != SVG
    assert preview.picture.getbbox()
    output = tmp_path / "proposed.svg"
    saved = save_coast(preview, output)
    assert [p.name for p in saved] == [
        "proposed.svg", "proposed.world.json", "proposed.geology.json"
    ]
    with pytest.raises(FileExistsError):
        save_coast(preview, output)
    # The world and its geology are ready to build: the author's geology and river are kept.
    adopted = read_world_project(saved[1])
    assert adopted.source.svg == preview.svg and adopted.name == drawn.name
    geology, _ = read_geology(saved[2])
    assert geology.world == adopted and recipe.rivers[0] in geology.rivers
    assert len(geology.rivers) > 1
    names = {c.id: c.name for c in adopted.continents}
    assert {names[d.continent_id]: d.profile.setting for d in geology.defaults} == {
        "West": "stable-interior", "East": "unspecified"
    }
    resolve_courses(planet_world(prepare_world_map(adopted), 0), geology)
    with pytest.raises(ValueError, match="outside"):
        save_coast(preview, build / "inside.svg")
    assert output.read_bytes() == preview.svg.encode()
    assert main(["world", "coast", str(build), "--strength", "0"]) == 0
    assert (
        main(
            [
                "world",
                "coast",
                str(build),
                "--strength",
                "0",
                "--output",
                str(tmp_path / "copy.svg"),
            ]
        )
        == 0
    )
    assert (tmp_path / "copy.svg").read_text(encoding="utf-8") == SVG
    assert not list(tmp_path.glob("copy.*.json"))  # an unchanged coast needs no new world
    with (build / FORMER_ICE).open("ab") as stream:
        stream.write(b"changed")
    with pytest.raises(ValueError, match="changed"):
        read_coast_source(build)
