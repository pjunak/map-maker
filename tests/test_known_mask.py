"""The land a party knows and the unknown overlay (LW-G1): known levels from the cells and
areas of a player export's map/known.npz, and `world view --mask`."""

from hashlib import sha256
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from map_maker.cli import main
from map_maker.terrain.adapters.archives import encode_archive
from map_maker.terrain.adapters.build_identity import canonical_json, file_sha256
from map_maker.terrain.adapters.known_mask import (
    PAPER_THEMES,
    UNKNOWN_GREY,
    KnownMask,
    known_level,
    paint_unknown,
    read_mask,
    unknown_fill,
)
from map_maker.terrain.adapters.map_overlays import OVERLAY_BY_ID, PLAYER
from map_maker.terrain.adapters.map_projection import MapProjection, view_lonlat
from map_maker.terrain.adapters.overlay_draw import PAPER
from map_maker.terrain.adapters.planet_build import PLANET_BUILD_SCHEMA, PLANET_BUILD_VERSION
from map_maker.terrain.application.planet_views import render_view
from map_maker.terrain.pipeline.planet_grid import face_angles

RADIUS_KM = 6000.0
LEVEL = 6  # 64 cells along a face edge: enough for a test


def _mask() -> KnownMask:
    """Known: the planet cells of the face +Z (the north polar cap), a region of 1,000 km
    about (20, 0) and a province of 300 km inside it."""
    edge = 2**LEVEL
    planet = np.zeros((6, edge, edge), dtype=np.uint8)
    planet[4] = 1
    areas = np.array([[20.0, 0.0, 1000.0, 1.0], [22.0, 1.0, 300.0, 2.0]])
    return KnownMask(planet, areas)


def _write_mask(mask: KnownMask, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    tables = {"planet": {"known": mask.planet},
              "area": {"lon": mask.areas[:, 0], "lat": mask.areas[:, 1], "km": mask.areas[:, 2],
                       "map": mask.areas[:, 3].astype(np.int8)}}
    path.write_bytes(encode_archive(tables))
    return path


def test_known_levels_of_cells_and_areas(tmp_path: Path) -> None:
    mask = _mask()
    lon = np.array([0.0, 18.0, 22.0, 20.0, 120.0, -150.0, 25.0])
    lat = np.array([89.0, 0.0, 1.0, 8.5, 0.0, 70.0, -9.5])
    level = known_level(mask, lon, lat, RADIUS_KM)
    assert level.tolist() == [0, 1, 2, 1, -1, 0, -1]
    xyz = np.array([[0.0, 0.0, 1.0]])
    assert face_angles(xyz)[0].tolist() == [4]
    assert read_mask(_write_mask(mask, tmp_path / "party.player/map/known.npz").parents[1]
                     ).level == LEVEL
    with pytest.raises(ValueError, match="known land"):
        read_mask(tmp_path)


def test_the_unknown_overlay_paints_paper_or_grey() -> None:
    assert OVERLAY_BY_ID["unknown"].source == PLAYER
    assert unknown_fill("parchment") == PAPER and "parchment" in PAPER_THEMES
    assert unknown_fill("atlas") == UNKNOWN_GREY
    image = Image.new("RGBA", (4, 2), (10, 20, 30, 0))
    painted = np.asarray(paint_unknown(image, np.array([[True, False, False, False],
                                                        [False, False, False, True]]), "atlas"))
    assert painted[0, 0].tolist() == [*UNKNOWN_GREY, 255]
    assert painted[0, 1].tolist() == [10, 20, 30, 0]


def _planet(folder: Path) -> Path:
    """A planet build with an atlas only: each pixel's colour tells its place."""
    folder.mkdir()
    lon = (np.arange(720) + 0.5) / 720 * 360 - 180
    lat = 90 - (np.arange(360) + 0.5) / 360 * 180
    pixels = np.zeros((360, 720, 3), dtype=np.uint8)
    pixels[..., 0] = ((lon + 180) / 360 * 200 + 20).astype(np.uint8)[None, :]
    pixels[..., 1] = ((lat + 90) / 180 * 200 + 20).astype(np.uint8)[:, None]
    pixels[..., 2] = 90
    Image.fromarray(pixels).save(folder / "atlas.png")
    manifest: dict[str, object] = {
        "schema": PLANET_BUILD_SCHEMA, "version": PLANET_BUILD_VERSION,
        "world_frame": {"radius_km": RADIUS_KM, "central_meridian_deg": 0.0},
        "outputs": {"atlas.png": {"sha256": file_sha256(folder / "atlas.png")}},
    }
    manifest["build_sha256"] = sha256(canonical_json(manifest)).hexdigest()
    (folder / "manifest.json").write_bytes(canonical_json(manifest))
    return folder


@pytest.mark.parametrize("projection", [
    MapProjection("globe", 20.0, 10.0, 0.0, 1.0),
    MapProjection("north-polar", 0.0, 0.0, 30.0, 1.0),
    MapProjection("equirectangular", 0.0, 0.0, 0.0, 1.0),
])
def test_a_view_with_a_mask_paints_exactly_the_unknown_land(tmp_path: Path,
                                                            projection: MapProjection) -> None:
    planet = _planet(tmp_path / "planet")
    mask = _mask()
    plain = np.asarray(render_view(planet, "atlas", projection, 200))
    masked = np.asarray(render_view(planet, "atlas", projection, 200, mask=mask))
    size = (plain.shape[1], plain.shape[0])
    lon, lat, on = view_lonlat(projection, size)
    unknown = on & (known_level(mask, lon, lat, RADIUS_KM) < 0)
    assert 0 < unknown.mean() < 1
    assert (masked[unknown] == UNKNOWN_GREY).all()
    assert np.array_equal(masked[~unknown], plain[~unknown])
    assert not (plain[unknown] == UNKNOWN_GREY).all(axis=1).any()


def test_world_view_takes_a_mask(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    planet = _planet(tmp_path / "planet")
    export = tmp_path / "party.player"
    _write_mask(_mask(), export / "map/known.npz")
    output = tmp_path / "view.png"
    assert main(["world", "view", str(planet), "--theme", "atlas", "--pixels", "128",
                 "--output", str(output), "--mask", str(export)]) == 0
    with Image.open(output) as image:
        assert (np.asarray(image) == UNKNOWN_GREY).all(axis=2).any()
    assert main(["world", "view", str(planet), "--output", str(tmp_path / "bad.png"),
                 "--mask", str(tmp_path)]) == 1
    assert "known land" in capsys.readouterr().err
