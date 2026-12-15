"""An explicit coast proposal, its mesh invariants and the new map it writes."""

from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import Point, Polygon, box

from map_maker.cli import main
from map_maker.terrain.adapters.coast_step import CoastSource, coast_svg, read_coast_source
from map_maker.terrain.adapters.planet_build import FORMER_ICE
from map_maker.terrain.adapters.world_svg import drawn_coast_detail_km, parse_world_svg
from map_maker.terrain.application.coast import preview_coast, save_coast
from map_maker.terrain.application.planet import build_planet
from map_maker.terrain.application.world import propose_group_assignments, save_world
from map_maker.terrain.domain.planet import PlanetSettings
from map_maker.terrain.domain.world import WorldFrame, WorldProject
from map_maker.terrain.pipeline.coast_step import CoastInput, CoastSettings, improve_coast
from map_maker.terrain.pipeline.control import CancellationToken, GenerationCancelled
from map_maker.terrain.pipeline.planet_forcing import coast_distance, land_on_mesh, node_source_xy
from map_maker.terrain.pipeline.planet_mesh import build_mesh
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
    for settings in (CoastSettings(0), CoastSettings(2, False, False)):
        same = improve_coast(coast, settings)
        assert np.array_equal(same.land, initial)
        assert same.after_km == same.before_km
    one = improve_coast(coast, CoastSettings())
    two = improve_coast(coast, CoastSettings(2))
    assert 0 < one.drowned_km2 < two.drowned_km2
    assert 0 < one.raised_km2 < two.raised_km2
    assert not np.any((initial != one.land) & (two.land == initial))
    bays = improve_coast(coast, CoastSettings(2, islands=False))
    islands = improve_coast(coast, CoastSettings(2, inlets=False))
    assert bays.raised_km2 == islands.drowned_km2 == 0.0
    assert np.array_equal(bays.land | (islands.land & ~initial), two.land)
    assert np.array_equal(coast.land, initial)
    assert np.array_equal(one.land, improve_coast(coast, CoastSettings()).land)
    assert not np.array_equal(
        one.land, improve_coast(replace(coast, master_seed=19), CoastSettings()).land
    )
    closed = replace(coast, receiver=np.full_like(coast.receiver, -1), former_ice=None)
    assert improve_coast(closed, CoastSettings(2, islands=False)).drowned_km2 == 0.0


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


def test_verified_build_preview_and_exclusive_save(tmp_path: Path) -> None:
    path, build = tmp_path / "source.world.json", tmp_path / "build"
    save_world(project(SVG), path)
    build_planet(
        path,
        build,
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
    save_coast(preview, output)
    with pytest.raises(FileExistsError):
        save_coast(preview, output)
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
    with (build / FORMER_ICE).open("ab") as stream:
        stream.write(b"changed")
    with pytest.raises(ValueError, match="changed"):
        read_coast_source(build)
