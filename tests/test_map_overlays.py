"""Overlays above any theme (ADR-0171, LW-I3): projection agreement, areas, labels,
levels of detail, switching and GeoJSON."""

from math import radians
from pathlib import Path

import numpy as np
import pytest
from numpy.typing import NDArray
from PIL import Image, ImageDraw

from map_maker.terrain.adapters import overlay_draw
from map_maker.terrain.adapters.map_overlays import (
    Areas,
    Labels,
    Lines,
    Overlay,
    Points,
    Rings,
    Shape,
    read_geojson,
    write_geojson,
)
from map_maker.terrain.adapters.map_projection import (
    MapProjection,
    MapTexture,
    lonlat_screen,
    lonlat_screen_many,
    render,
    screen_lonlat,
)
from map_maker.terrain.adapters.mesh_regions import (
    MeshEdges,
    NodeLookup,
    area_overlay,
    region_centres,
    region_neighbours,
    region_rings,
)
from map_maker.terrain.adapters.overlay_draw import (
    LABEL_SPAN_PX,
    ScreenFrame,
    compose_areas,
    draw_overlays,
    flat_frame,
    place_labels,
    projection_frame,
    quiet,
    thin,
    window_frame,
)
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_patch import inverse_aeqd

RADIUS_KM = 1000.0
VIEWS = (
    MapProjection("equirectangular", 20.0),
    MapProjection("globe", 30.0, 20.0),
    MapProjection("globe", 30.0, 20.0, zoom=3.0),
    MapProjection("north-polar", 10.0, limit_deg=-30.0),
    MapProjection("south-polar", -60.0, limit_deg=30.0),
)
SIZE = (320, 240)
FILLS = np.array([(220, 60, 40, 255), (40, 120, 220, 255), (60, 170, 70, 255)], np.uint8)


def _turned(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Great-circle angle between two places, in degrees."""
    pa = np.array([np.cos(radians(a[1])) * np.cos(radians(a[0])),
                   np.cos(radians(a[1])) * np.sin(radians(a[0])), np.sin(radians(a[1]))])
    pb = np.array([np.cos(radians(b[1])) * np.cos(radians(b[0])),
                   np.cos(radians(b[1])) * np.sin(radians(b[0])), np.sin(radians(b[1]))])
    return float(np.degrees(np.arccos(np.clip(pa @ pb, -1, 1))))


@pytest.fixture(scope="module")
def mesh() -> SphereMesh:
    return build_mesh(3000, RADIUS_KM * 1000, seed=7)


@pytest.fixture(scope="module")
def edges(mesh: SphereMesh) -> MeshEdges:
    return MeshEdges.of(mesh.xyz, mesh.triangles)


def sectors(mesh: SphereMesh) -> NDArray[np.int32]:
    """Three regions by longitude north of 60°S, none south of it; a hole of none in
    region 0."""
    lon, lat = np.degrees(mesh.lon), np.degrees(mesh.lat)
    region = np.where(lat > -60, ((lon + 180) // 120).astype(np.int32) % 3, -1).astype(np.int32)
    hole = (np.abs(lon + 120) < 12) & (np.abs(lat - 10) < 12)
    return np.where(hole, -1, region).astype(np.int32)


def test_many_positions_match_the_single_position_mapping() -> None:
    rng = np.random.default_rng(1)
    lon, lat = rng.uniform(-180, 180, 300), rng.uniform(-89, 89, 300)
    for view in VIEWS:
        x, y, shown = lonlat_screen_many(view, SIZE, lon, lat)
        for k in range(len(lon)):
            single = lonlat_screen(view, SIZE, float(lon[k]), float(lat[k]))
            assert (single is not None) == bool(shown[k])
            if single is not None:
                assert x[k] == pytest.approx(single[0], abs=1e-9)
                assert y[k] == pytest.approx(single[1], abs=1e-9)


def test_a_place_is_drawn_where_every_projection_shows_it() -> None:
    """The gate: the same world position maps to the drawn position within a pixel."""
    places = [(25.0, 30.0), (60.0, -5.0), (-10.0, 50.0), (35.0, 15.0)]
    for view in VIEWS:
        frame = projection_frame(view, SIZE, RADIUS_KM)
        pixel_deg = np.degrees(1.0 / (frame.px_per_km * RADIUS_KM))
        for lon, lat in places:
            at = lonlat_screen(view, SIZE, lon, lat)
            if at is None or not (4 < at[0] < SIZE[0] - 4 and 4 < at[1] < SIZE[1] - 4):
                continue
            mark = Points.of([lon], [lat], radius=2.0, fill=(255, 0, 0, 255),
                             outline=(255, 0, 0, 255), keep=True)
            image, _ = draw_overlays(Image.new("RGB", SIZE, (0, 0, 0)), frame, [("p", mark)])
            red = np.asarray(image)[..., 0] > 128
            ys, xs = np.nonzero(red)
            centre = (xs.mean() + 0.5, ys.mean() + 0.5)
            assert abs(centre[0] - at[0]) <= 1 and abs(centre[1] - at[1]) <= 1
            back = screen_lonlat(view, SIZE, *centre)
            assert back is not None
            # A pixel spans at most twice the centre's arc in these views.
            assert _turned(back, (lon, lat)) <= 2 * pixel_deg * 1.5


def test_the_flat_map_and_regional_frames_place_like_their_images() -> None:
    view = MapProjection("equirectangular", 20.0)
    projected = projection_frame(view, (360, 180), RADIUS_KM)
    canvas = flat_frame((0.0, 0.0, 360.0, 180.0), (360, 180), 20.0, RADIUS_KM)
    lon, lat = np.array([-170.0, 0.0, 100.0]), np.array([-80.0, 10.0, 60.0])
    a, b = projected.project(lon, lat), canvas.project(lon, lat)
    assert np.allclose(a[0], b[0]) and np.allclose(a[1], b[1])
    # A regional window: pixel centres come from the inverse azimuthal projection.
    pixels, radius_m, planet_m = 64, 300_000.0, RADIUS_KM * 1000
    window = window_frame((40.0, 35.0), radius_m, planet_m, (0.0, 0.0, 64.0, 64.0), (64, 64))
    cols = (np.arange(pixels) + 0.5) / pixels * 2 * radius_m - radius_m
    gx, gy = np.meshgrid(cols, -cols)
    xyz = inverse_aeqd(gx.ravel(), gy.ravel(), 40.0, 35.0, planet_m)
    plon = np.degrees(np.arctan2(xyz[:, 1], xyz[:, 0]))
    plat = np.degrees(np.arcsin(xyz[:, 2]))
    x, y, shown = window.project(plon, plat)
    assert shown.all()
    expected_x, expected_y = np.meshgrid(np.arange(pixels) + 0.5, np.arange(pixels) + 0.5)
    assert np.abs(x - expected_x.ravel()).max() < 1e-6
    assert np.abs(y - expected_y.ravel()).max() < 1e-6


def test_region_outlines_are_closed_and_run_between_their_regions(
        mesh: SphereMesh, edges: MeshEdges) -> None:
    region = sectors(mesh)
    rings = region_rings(edges, region)
    lookup = NodeLookup(mesh.xyz)
    for k in range(len(rings.starts) - 1):
        a, b = int(rings.starts[k]), int(rings.starts[k + 1])
        p, q = rings.xyz[a:b], np.roll(rings.xyz[a:b], -1, axis=0)
        middle = (p + q) / np.linalg.norm(p + q, axis=1, keepdims=True)
        left = np.cross(middle, q - p)
        left /= np.linalg.norm(left, axis=1, keepdims=True)
        inside = middle + 1e-4 * left
        outside = middle - 1e-4 * left
        inside /= np.linalg.norm(inside, axis=1, keepdims=True)
        outside /= np.linalg.norm(outside, axis=1, keepdims=True)
        assert (region[lookup.nearest(inside)] == rings.region[k]).all()
        assert (region[lookup.nearest(outside)] == rings.other[a:b]).all()


def test_outer_rings_hold_their_holes(mesh: SphereMesh, edges: MeshEdges) -> None:
    areas = area_overlay(edges, sectors(mesh), FILLS, outline=None, ids=["a", "b", "c"])
    rings = areas.rings
    holes = np.flatnonzero(rings.outer != np.arange(rings.count))
    assert len(holes) == 1  # the hole of none in region 0
    assert rings.region[holes[0]] == 0 and rings.region[rings.outer[holes[0]]] == 0
    assert sorted(set(rings.region.tolist())) == [0, 1, 2]
    pairs = region_neighbours(edges, sectors(mesh))
    assert [tuple(p) for p in pairs.tolist()] == [(0, 1), (0, 2), (1, 2)]
    lon, lat, area = region_centres(mesh.xyz, mesh.area_m2, sectors(mesh), 3)
    assert area.sum() == pytest.approx(mesh.area_m2[sectors(mesh) >= 0].sum())
    assert ((lon + 180) // 120).astype(int).tolist() == [0, 1, 2]
    assert (lat > -60).all()


def test_a_filled_area_is_the_same_in_flat_globe_and_polar_views(
        mesh: SphereMesh, edges: MeshEdges) -> None:
    region = sectors(mesh)
    lookup = NodeLookup(mesh.xyz)
    nearest = lookup.world(256, 512, 0.0)
    world = compose_areas(Image.new("RGB", (512, 256), (90, 90, 90)), region[nearest], FILLS)
    texture = MapTexture.from_image(world)
    # Places deep inside a region: every node within 15° has its region.
    lon, lat = np.degrees(mesh.lon), np.degrees(mesh.lat)
    angle = np.degrees(np.arccos(np.clip(mesh.xyz @ mesh.xyz.T, -1, 1)))
    deep = [n for n in range(0, mesh.size, 17)
            if region[n] >= 0 and (region[angle[n] < 15] == region[n]).all()]
    assert len(deep) > 20
    checked = 0
    for view in VIEWS:
        image = np.asarray(render(texture, view, SIZE))
        x, y, shown = lonlat_screen_many(view, SIZE, lon[deep], lat[deep])
        for k, n in enumerate(deep):
            if not shown[k] or not (0 <= x[k] < SIZE[0] and 0 <= y[k] < SIZE[1]):
                continue
            # A globe shades its disc, so compare colours by their direction.
            pixel: NDArray[np.float64] = image[int(y[k]), int(x[k])].astype(np.float64)
            fills: NDArray[np.float64] = FILLS[:, :3].astype(np.float64)
            cosine: NDArray[np.float64] = (fills @ pixel) / np.linalg.norm(fills, axis=1) / float(
                np.linalg.norm(pixel))
            assert int(np.argmax(cosine)) == region[n] and cosine.max() > 0.999
            checked += 1
    assert checked > 60


def test_labels_never_overlap_and_the_best_ranked_comes_first() -> None:
    rng = np.random.default_rng(5)
    count = 400
    frame = projection_frame(MapProjection("equirectangular"), (400, 200), RADIUS_KM)
    labels = Labels.of(rng.uniform(-170, 170, count), rng.uniform(-70, 70, count),
                       [f"Town {k}" for k in range(count)], size=rng.uniform(9, 16, count),
                       rank=rng.uniform(0, 1, count), offset=3.0,
                       ids=[str(k) for k in range(count)])
    placed = place_labels(frame, [labels], set(), {})
    assert 10 < len(placed) < count
    boxes = np.array([p.box for p in placed])
    assert (boxes[:, 0] >= 0).all() and (boxes[:, 2] <= 400).all()
    assert (boxes[:, 1] >= 0).all() and (boxes[:, 3] <= 200).all()
    for i in range(len(boxes)):
        for j in range(i + 1, len(boxes)):
            a, b = boxes[i], boxes[j]
            assert a[2] <= b[0] or b[2] <= a[0] or a[3] <= b[1] or b[3] <= a[1]
    best = int(np.argmax(labels.rank))
    assert placed[0].text == f"Town {best}"


def test_an_area_label_shows_where_its_area_spans_enough_pixels() -> None:
    labels = Labels.of([0.0], [0.0], ["Realm"], size=14, rank=1.0, span_km=300.0)
    for zoom, shown in ((1.0, False), (8.0, True)):
        view = MapProjection("globe", 0.0, 0.0, zoom=zoom)
        frame = projection_frame(view, (300, 300), RADIUS_KM)
        assert (300.0 * frame.px_per_km >= LABEL_SPAN_PX) == shown
        assert bool(place_labels(frame, [labels], set(), {})) == shown


def test_thinning_keeps_capitals_and_shows_more_when_zoomed_in() -> None:
    rng = np.random.default_rng(3)
    count = 2000
    lon, lat = rng.uniform(-2, 2, count), rng.uniform(-2, 2, count)
    keep = np.zeros(count, bool)
    keep[:5] = True
    points = Points.of(lon, lat, radius=2.0, fill=(0, 0, 0, 255), rank=rng.uniform(0, 1, count),
                       keep=keep, spacing=12.0, ids=[str(k) for k in range(count)])
    shown: list[int] = []
    for zoom in (1.0, 4.0, 16.0):
        frame = projection_frame(MapProjection("globe", 0.0, 0.0, zoom=zoom), (400, 400),
                                 RADIUS_KM)
        picked = thin(frame, points)
        x, y, visible = frame.project(lon, lat)
        on_screen = visible & (x >= 0) & (x <= 400) & (y >= 0) & (y <= 400)
        assert set(np.flatnonzero(keep & on_screen).tolist()) <= set(picked.tolist())
        others = picked[~keep[picked]]
        cells = {(int(x[n] // 12), int(y[n] // 12)) for n in others}
        assert len(cells) == len(others)  # one point at most per cell
        shown.append(len(picked))
    assert shown[0] < shown[1] < shown[2]


def _sample_layers(mesh: SphereMesh, edges: MeshEdges) -> list[tuple[str, Overlay]]:
    region = sectors(mesh)
    areas = area_overlay(
        edges, region, FILLS, outline=lambda own, other, across: other >= 0,
        outline_colour=np.array([(20, 20, 20, 255)] * 3, np.uint8), outline_width=2,
        ids=["a", "b", "c"], names=["A", "B", "C"])
    lines = Lines.of([(np.array([170.0, -170.0, -160.0]), np.array([10.0, 12.0, 30.0])),
                      (np.array([0.0, 30.0]), np.array([0.0, 20.0]))],
                     colour=[(200, 0, 0, 255), (0, 0, 200, 255)], width=[3.0, 1.0],
                     dashed=[False, True], ids=["r1", "r2"], names=["Road", "Lane"])
    points = Points.of([10.0, 40.0], [10.0, 25.0], radius=[4.0, 3.0],
                       fill=[(250, 250, 0, 255), (0, 250, 250, 255)],
                       shape=[Shape.STAR, Shape.CIRCLE], keep=[True, False], spacing=10.0,
                       ids=["t1", "t2"], names=["Capital", "Town"])
    labels = Labels.of([10.0, 40.0], [10.0, 25.0], ["Capital", "Town"], size=[14.0, 11.0],
                       rank=[1.0, 0.5], offset=[4.0, 3.0], of_layer="towns", ids=["t1", "t2"])
    return [("kingdoms", areas), ("roads", lines), ("towns", points), ("names", labels)]


def test_every_layer_switches_alone(mesh: SphereMesh, edges: MeshEdges) -> None:
    layers = _sample_layers(mesh, edges)
    frame = projection_frame(MapProjection("equirectangular"), (720, 360), RADIUS_KM)
    blank = Image.new("RGB", (720, 360), (128, 128, 128))

    def drawn(chosen: list[tuple[str, Overlay]]) -> NDArray[np.uint8]:
        return np.asarray(draw_overlays(blank, frame, chosen)[0])

    nothing = drawn([])
    everything = drawn(layers)
    for k, layer in enumerate(layers):
        without = drawn(layers[:k] + layers[k + 1:])
        assert (without != everything).any(), layer[0]
        if layer[0] != "names":
            assert (drawn([layer]) != nothing).any(), layer[0]
    # Names follow the layer they name: shown with the towns, hidden without them.
    towns, names = layers[2], layers[3]
    assert (drawn([towns, names]) != drawn([towns])).any()
    assert not (drawn([names]) != nothing).any()


def test_geojson_reads_back_with_the_same_geometry(
        mesh: SphereMesh, edges: MeshEdges, tmp_path: Path) -> None:
    layers = _sample_layers(mesh, edges)
    path = write_geojson(tmp_path / "overlays.geojson", layers)
    read = read_geojson(path)
    assert set(read) == {name for name, _ in layers}
    for name, written in layers:
        back = read[name]
        if isinstance(written, Areas):
            assert isinstance(back, Rings)
            rings = written.rings
            assert back.count == rings.count
            # Rings come back per region in the written order of outer rings and holes.
            order: list[int] = []
            for region in range(written.count):
                for k in np.flatnonzero((rings.region == region) & (rings.outer == np.arange(
                        rings.count))).tolist():
                    holes: list[int] = np.flatnonzero((rings.outer == k) & (
                        np.arange(rings.count) != k)).tolist()
                    order.extend([k, *holes])
            for got, k in enumerate(order):
                a, b = rings.ring(k)
                c, d = back.ring(got)
                assert np.abs((a - c + 180) % 360 - 180).max() < 1e-8
                assert np.abs(b - d).max() < 1e-8
            assert np.array_equal(back.region, rings.region[order])
            continue
        assert type(back) is type(written) and not isinstance(back, Rings)
        assert np.abs((back.lon - written.lon + 180) % 360 - 180).max() < 1e-8
        assert np.abs(back.lat - written.lat).max() < 1e-8
        assert back.ids == written.ids
        if isinstance(written, Lines):
            assert isinstance(back, Lines)
            assert np.array_equal(back.starts, written.starts)
            assert np.array_equal(back.colour, written.colour)
            assert np.array_equal(back.dashed, written.dashed)
        if isinstance(written, Points):
            assert isinstance(back, Points)
            assert np.array_equal(back.shape, written.shape)
            assert np.array_equal(back.keep, written.keep)
        if isinstance(written, Labels):
            assert isinstance(back, Labels)
            assert back.text == written.text and back.of_layer == written.of_layer


def test_quiet_keeps_shading_and_political_fills_keep_it_too() -> None:
    gradient = np.tile(np.linspace(40, 220, 64, dtype=np.float32)[None, :, None], (8, 1, 3))
    image = Image.fromarray(gradient.astype(np.uint8))
    base = np.asarray(quiet(image), dtype=float)
    assert (np.diff(base[..., 0], axis=1) >= 0).all()  # still brighter to the right
    regions = np.zeros((8, 64), np.int32)
    tinted = np.asarray(compose_areas(quiet(image), regions,
                                      np.array([(200, 120, 90, 160)], np.uint8), multiply=True),
                        dtype=float)
    assert (np.diff(tinted[..., 0], axis=1) >= 0).all()
    assert tinted[0, -1, 0] > tinted[0, 0, 0] + 40


def test_frames_mark_what_they_cannot_show() -> None:
    frame: ScreenFrame = projection_frame(MapProjection("globe", 0.0, 0.0), (200, 200),
                                          RADIUS_KM)
    _, _, shown = frame.project(np.array([0.0, 180.0]), np.array([0.0, 0.0]))
    assert shown.tolist() == [True, False]
    lines = Lines.of([(np.array([0.0, 180.0]), np.array([0.0, 0.0]))],
                     colour=(255, 255, 255, 255), width=1.0)
    image, _ = draw_overlays(Image.new("RGB", (200, 200)), frame, [("l", lines)])
    assert not np.asarray(image).any()  # a line to the far side is not drawn across


def test_labels_can_write_accented_names() -> None:
    font = overlay_draw._font(24)  # pyright: ignore[reportPrivateUsage]

    def drawn(letter: str) -> bytes:
        image = Image.new("L", (48, 48))
        ImageDraw.Draw(image).text((8, 8), letter, 255, font)
        return image.tobytes()

    unknown = drawn("\uffff")  # the box drawn for a letter the font lacks
    assert all(drawn(letter) != unknown for letter in "čďěňřšťůžáéíóúýłøæþß")
