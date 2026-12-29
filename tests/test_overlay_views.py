"""The political theme and the year as a setting of the view (LW-I3, ADR-0171)."""

import numpy as np
import pytest
from numpy.typing import NDArray
from PIL import Image

from map_maker.terrain.adapters.map_overlays import (
    HISTORY,
    Labels,
    Overlay,
    OverlaySet,
    Points,
    Shape,
)
from map_maker.terrain.adapters.map_projection import (
    MapProjection,
    MapTexture,
    lonlat_screen_many,
    render,
)
from map_maker.terrain.adapters.map_views import (
    PREVIEW_LAYERS,
    THEME_BY_ID,
    THEMES,
    source_themes,
)
from map_maker.terrain.adapters.mesh_regions import MeshEdges, NodeLookup, area_overlay
from map_maker.terrain.adapters.overlay_draw import projection_frame, quiet, window_frame
from map_maker.terrain.application.overlay_views import OverlayChoice, OverlayScene
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_patch import inverse_aeqd

RADIUS_KM = 1500.0
FILLS = np.array([(214, 150, 112, 105), (124, 160, 206, 105), (150, 182, 104, 105)], np.uint8)
POLITICAL = THEME_BY_ID["political"]


class Source:
    """A history-like source: three kingdoms by longitude before year 200, two after;
    a capital at 30°E 20°N."""

    source = HISTORY
    name = "test"
    years = (1, 300)
    layer_ids = ("kingdoms", "capitals", "names")
    planet_sha256 = None

    def caption(self, year: int) -> str:
        return f"Test, year {year}."

    def __init__(self, mesh: SphereMesh, land: NDArray[np.bool_]) -> None:
        self.mesh, self.land = mesh, land
        self.edges = MeshEdges.of(mesh.xyz, mesh.triangles)
        self.asked: list[int] = []

    def overlays(self, year: int) -> OverlaySet:
        self.asked.append(year)
        lon = np.degrees(self.mesh.lon)
        parts = 3 if year < 200 else 2
        region = np.where(self.land, ((lon + 180) * parts // 360).astype(np.int32),
                          -1).astype(np.int32)
        kingdoms = area_overlay(self.edges, region, FILLS[:parts],
                                outline=lambda own, other, across: other > own,
                                outline_colour=np.tile(np.array([(40, 30, 20, 255)], np.uint8),
                                                       (parts, 1)),
                                ids=[f"k{k}" for k in range(parts)])
        capitals = Points.of([30.0], [20.0], radius=5.0, fill=(255, 0, 0, 255),
                             outline=(255, 0, 0, 255), shape=Shape.STAR, keep=True, ids=["c"])
        names = Labels.of([30.0], [20.0], ["Seat"], size=12, rank=1.0, offset=5.0,
                          of_layer="capitals", ids=["c"])
        layers: dict[str, Overlay] = {"kingdoms": kingdoms, "capitals": capitals,
                                      "names": names}
        return OverlaySet(layers)


@pytest.fixture(scope="module")
def mesh() -> SphereMesh:
    return build_mesh(3000, RADIUS_KM * 1000, seed=5)


@pytest.fixture()
def scene(mesh: SphereMesh) -> OverlayScene:
    land = np.degrees(mesh.lat) > -40
    return OverlayScene(Source(mesh, land), land, NodeLookup(mesh.xyz))


def relief(width: int = 512) -> Image.Image:
    """A grey relief with shading that rises to the east."""
    shade = np.tile(np.linspace(90, 200, width, dtype=np.float32)[None, :, None],
                    (width // 2, 1, 3))
    return Image.fromarray(shade.astype(np.uint8))


def hue(pixel: NDArray[np.uint8]) -> NDArray[np.float64]:
    value = pixel[:3].astype(np.float64)
    return value / np.linalg.norm(value)


def test_the_political_theme_is_drawn_from_the_history_not_the_planet() -> None:
    assert POLITICAL.source == HISTORY and POLITICAL.areas == "kingdoms"
    assert POLITICAL.base in {t.id for t in THEMES}
    assert POLITICAL not in THEMES and POLITICAL.label not in PREVIEW_LAYERS
    assert source_themes(HISTORY) == (POLITICAL,)


def test_the_political_map_colours_kingdoms_over_quiet_relief(scene: OverlayScene,
                                                              mesh: SphereMesh) -> None:
    choice = OverlayChoice(100, frozenset())
    base = relief()
    drawn = np.asarray(scene.world(base, 0.0, choice, POLITICAL, base))
    quiet_base = np.asarray(quiet(base))
    # Sea (south of 40°S) is pale blue over the quiet relief; each kingdom has its own
    # colour.
    sea = drawn[-10:].astype(int)
    assert (sea[..., 2] > sea[..., 0]).all() and (sea.mean(axis=(0, 1)) > quiet_base[-10:]
                                                  .mean(axis=(0, 1))).all()
    row = 256 // 2 - 20  # about 14°N
    western, eastern = drawn[row, 40], drawn[row, 470]
    assert not np.allclose(hue(western), hue(eastern), atol=0.02)
    # Relief shading still shows: brighter to the east inside one kingdom.
    assert int(drawn[row, 120:160, 0].astype(int)[-1]) > int(drawn[row, 120:160, 0][0])


def test_the_year_is_a_setting_of_the_view(scene: OverlayScene) -> None:
    base = relief()
    early = np.asarray(scene.world(base, 0.0, OverlayChoice(150, frozenset()), POLITICAL, base))
    again = np.asarray(scene.world(base, 0.0, OverlayChoice(150, frozenset()), POLITICAL, base))
    late = np.asarray(scene.world(base, 0.0, OverlayChoice(250, frozenset()), POLITICAL, base))
    assert np.array_equal(early, again) and (early != late).any()
    assert isinstance(scene.source, Source) and scene.source.asked == [150, 250]  # kept


def test_area_layers_fill_other_themes_only_when_switched_on(scene: OverlayScene) -> None:
    base = relief()
    off = np.asarray(scene.world(base, 0.0, OverlayChoice(100, frozenset({"capitals"}))))
    on = np.asarray(scene.world(base, 0.0, OverlayChoice(100, frozenset({"kingdoms"}))))
    assert np.array_equal(off, np.asarray(base))
    assert (on != np.asarray(base)).any()
    assert np.array_equal(on[-10:], np.asarray(base)[-10:])  # not on the sea


def test_overlays_agree_in_flat_globe_polar_and_regional_views(scene: OverlayScene,
                                                               mesh: SphereMesh) -> None:
    choice = OverlayChoice(100, frozenset({"kingdoms", "capitals", "names"}))
    base = relief()
    texture = MapTexture.from_image(scene.world(base, 0.0, choice, POLITICAL, base))
    size = (300, 300)
    for view in (MapProjection("equirectangular"), MapProjection("globe", 30.0, 20.0),
                 MapProjection("north-polar", 30.0, limit_deg=-20.0)):
        shown = (600, 300) if view.kind == "equirectangular" else size
        frame = projection_frame(view, shown, RADIUS_KM)
        image, drawn = scene.paint(render(texture, view, shown), frame, choice)
        assert drawn.point_count["capitals"] == 1 and drawn.labels[0][0] == "Seat"
        x, y, _ = lonlat_screen_many(view, shown, np.array([30.0]), np.array([20.0]))
        red = np.asarray(image)
        star = (red[..., 0] > 240) & (red[..., 1] < 20) & (red[..., 2] < 20)
        ys, xs = np.nonzero(star)
        assert abs(xs.mean() + 0.5 - x[0]) <= 1 and abs(ys.mean() + 0.5 - y[0]) <= 1
    # A regional map centred on the capital: the same kingdom colour as the world map.
    pixels, radius_m = 128, 200_000.0
    cols = (np.arange(pixels) + 0.5) / pixels * 2 * radius_m - radius_m
    gx, gy = np.meshgrid(cols, -cols)
    points = inverse_aeqd(gx.ravel(), gy.ravel(), 30.0, 20.0, RADIUS_KM * 1000)
    window_base = Image.new("RGB", (pixels, pixels), (150, 150, 150))
    filled = scene.window(window_base, "w", points, np.ones((pixels, pixels), bool), choice,
                          POLITICAL, window_base)
    centre = np.asarray(filled)[pixels // 2, pixels // 2]
    world = np.asarray(scene.world(base, 0.0, choice, POLITICAL, base))
    at = world[int((90 - 20) / 180 * 256), int((30 + 180) / 360 * 512)]
    assert np.allclose(hue(centre), hue(at), atol=0.03)
    frame = window_frame((30.0, 20.0), radius_m, RADIUS_KM * 1000,
                         (0.0, 0.0, float(pixels), float(pixels)), (pixels, pixels))
    image, drawn = scene.paint(filled, frame, choice)
    star = np.asarray(image)
    hits = np.nonzero((star[..., 0] > 240) & (star[..., 1] < 20))
    assert abs(hits[1].mean() + 0.5 - pixels / 2) <= 1
    assert abs(hits[0].mean() + 0.5 - pixels / 2) <= 1


def test_regional_marks_stay_inside_the_map_disc() -> None:
    from map_maker.terrain.adapters.overlay_draw import draw_overlays

    rect = (50.0, 50.0, 250.0, 250.0)
    frame = window_frame((0.0, 0.0), 300_000.0, RADIUS_KM * 1000, rect, (300, 300))
    # One place at the window's centre, one in its square's corner beyond the disc.
    corner = inverse_aeqd(np.array([280_000.0]), np.array([280_000.0]), 0.0, 0.0,
                          RADIUS_KM * 1000)[0]
    lon = [0.0, float(np.degrees(np.arctan2(corner[1], corner[0])))]
    lat = [0.0, float(np.degrees(np.arcsin(corner[2])))]
    marks = Points.of(lon, lat, radius=4.0, fill=(255, 0, 0, 255), outline=(255, 0, 0, 255),
                      keep=True, ids=["in", "out"])
    names = Labels.of(lon, lat, ["Inside", "Outside"], size=12, rank=1.0, offset=4.0,
                      of_layer="p", ids=["in", "out"])
    image, drawn = draw_overlays(Image.new("RGB", (300, 300)), frame,
                                 [("p", marks), ("n", names)])
    pixels = np.asarray(image)
    hits = np.nonzero(pixels[..., 0] > 200)
    assert hits[0].size and (np.hypot(hits[1] + 0.5 - 150, hits[0] + 0.5 - 150) <= 100).all()
    for _, box in drawn.labels:
        assert box[0] >= 50 and box[2] <= 250 and box[1] >= 50 and box[3] <= 250
