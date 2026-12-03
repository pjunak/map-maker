# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Continental margins by type and land-part size, and the coastal trench (ADR-0189, P2),
on synthetic spheres."""

from functools import cache
from types import SimpleNamespace
from typing import Any, cast

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_margins import (
    FRONT_BALL_M,
    PART_AREA_M2,
    RISE_KM,
    Margins,
    coast_points,
    coastal_trench,
    continental_margins,
    land_part_area,
)
from map_maker.terrain.pipeline.planet_tectonics import Tectonics

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

SEED = 3
RADIUS = 2.0e6


def _cap(mesh: SphereMesh, lon: float, lat: float, radius_m: float) -> B:
    lo, la = np.radians(lon), np.radians(lat)
    centre = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    return mesh.xyz @ centre > np.cos(radius_m / RADIUS)


@cache
def world(nodes: int = 100_000) -> tuple[SphereMesh, B, F64, B]:
    """A north polar continent (about 12 M km²) and a small island (about 7,000 km²) on
    the equator, on a small planet (about 22 km between nodes)."""
    mesh = build_mesh(nodes, RADIUS, 6)
    island = _cap(mesh, 0.0, 0.0, 48e3)
    land = (mesh.xyz[:, 2] > 0.5) | island
    return mesh, land, coast_distance(mesh, land), island


def moving_east(mesh: SphereMesh) -> Tectonics:
    """One plate turning about the pole: everything moves east."""
    return cast(Tectonics, SimpleNamespace(
        plate=np.zeros(mesh.size, dtype=np.int64), rotation=np.array([[0.0, 0.0, 1e-8]]),
    ))


def test_land_parts_have_their_own_areas() -> None:
    mesh, land, _, island = world()
    area = land_part_area(mesh, land)
    assert np.all(area[~land] == 0)
    assert np.ptp(area[island]) == 0 and area[island][0] < PART_AREA_M2[0]
    continent = mesh.xyz[:, 2] > 0.5
    assert area[continent][0] == pytest.approx(mesh.area_m2[continent].sum())
    assert area[continent][0] > PART_AREA_M2[1]


def test_margin_values_vary_continuously_between_neighbouring_sea_nodes() -> None:
    # A continuous field's largest step between neighbours halves when the mesh spacing
    # halves; a seam where the nearest coast point jumps would keep its size.
    largest = []
    for nodes in (50_000, 200_000):
        mesh, land, coast, _ = world(nodes)
        water = ~land
        # Passive and active stretches along the continent's coast.
        active = (mesh.xyz[:, 0] > 0).astype(np.float64)
        m = continental_margins(mesh, water, coast, active, SEED)
        src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
        # Within 300 km of the coast. Values are spread from the 24 nearest coast points,
        # so midway between coasts farther apart than about 600 km (here the island and
        # the continent, 1,000 km apart) the set switches from one coast to the other.
        near = coast < 300e3
        wet = water[src] & water[mesh.nbr] & near[src] & near[mesh.nbr]
        largest.append([
            float(np.abs(np.log(v[src]) - np.log(v[mesh.nbr]))[wet].max())
            for v in (m.shelf_m, m.slope_m, m.rise_m)
        ] + [float(np.abs(m.kind[src] - m.kind[mesh.nbr])[wet].max())])
        assert m.kind[water].min() >= 0 and m.kind[water].max() <= 1 + 1e-9
        assert np.any(m.kind[water] > 0.9) and np.any(m.kind[water] < 0.1)
    ratio = np.array(largest[1]) / np.array(largest[0])
    assert np.all(ratio < 0.7), (largest, ratio)


def test_a_small_island_has_a_narrow_margin_and_no_rise() -> None:
    mesh, land, coast, _ = world()
    water = ~land
    m = continental_margins(mesh, water, coast, np.zeros(mesh.size), SEED)
    cp = coast_points(mesh, water, coast)
    by_island = cp[_cap(mesh, 0.0, 0.0, 120e3)[cp]]
    by_continent = cp[mesh.xyz[cp, 2] > 0.4]
    assert len(by_island) >= 10 and len(by_continent) > 500
    # Shares of the continental lengths at the small end: shelf 0.15, slope 0.5 and rise
    # 0.1, with each coast's own noise on top.
    for values, share in ((m.shelf_m, 0.4), (m.slope_m, 0.8), (m.rise_m, 0.2)):
        assert np.median(values[by_island]) < share * np.median(values[by_continent])


def test_the_coastal_trench_lies_only_on_the_side_the_land_moves_to() -> None:
    mesh, _, _, _ = world()
    island = _cap(mesh, 0.0, 0.0, 150e3)
    land = island.copy()
    water = ~land
    coast = coast_distance(mesh, land)
    m = continental_margins(mesh, water, coast, np.ones(mesh.size), SEED)
    trench = coastal_trench(mesh, water, coast, moving_east(mesh), m.kind, m.shelf_m).depth_m()
    assert np.all(trench[land] == 0) and trench.max() > 1500
    # Off a small island the trench lies 100-200 km out, as Earth's do off their arcs
    # (ADR-0189, P2), give or take one node (22 km).
    assert 100e3 - mesh.spacing_m <= coast[np.argmax(trench)] <= 200e3 + mesh.spacing_m
    deep = water & (trench > 300.0)
    # East of the island at lon 0 is +y; the trench lies ahead of the plate only, give or
    # take the ball its front is averaged over.
    assert np.all(mesh.xyz[deep, 1] > -FRONT_BALL_M / RADIUS)
    azimuth = np.degrees(np.arctan2(mesh.xyz[deep, 2], mesh.xyz[deep, 1]))
    filled = np.unique(np.floor((azimuth + 180) / 30)).size / 12
    assert filled < 0.6, filled
    # Without leading edges there is no trench.
    none = coastal_trench(mesh, water, coast, moving_east(mesh), np.zeros(mesh.size), m.shelf_m)
    assert np.all(none.weight == 0) and np.all(none.depth_m() == 0)


def test_the_same_seeds_give_the_same_margins_and_another_seed_others() -> None:
    mesh, land, coast, _ = world()
    water = ~land
    active = (mesh.xyz[:, 0] > 0).astype(np.float64)
    a = continental_margins(mesh, water, coast, active, SEED)
    b = continental_margins(mesh, water, coast, active, SEED)
    for x, y in zip(
        (a.shelf_m, a.slope_m, a.rise_m, a.kind), (b.shelf_m, b.slope_m, b.rise_m, b.kind),
        strict=True,
    ):
        assert np.array_equal(x, y)
    c = continental_margins(mesh, water, coast, active, SEED + 1)
    assert not np.array_equal(a.shelf_m, c.shelf_m) and np.array_equal(a.kind, c.kind)
    plates = moving_east(mesh)
    first = coastal_trench(mesh, water, coast, plates, a.kind, a.shelf_m)
    second = coastal_trench(mesh, water, coast, plates, b.kind, b.shelf_m)
    assert np.array_equal(first.weight, second.weight)
    assert np.array_equal(first.offset_m, second.offset_m)


def test_without_land_every_sea_node_has_the_passive_margin() -> None:
    mesh = build_mesh(2_000, RADIUS, 6)
    water = np.ones(mesh.size, dtype=bool)
    coast = np.full(mesh.size, np.inf)
    m = continental_margins(mesh, water, coast, np.zeros(mesh.size), SEED)
    assert np.all(m.rise_m == RISE_KM[0] * 1e3) and np.all(m.kind == 0)
    trench = coastal_trench(mesh, water, coast, moving_east(mesh), m.kind, m.shelf_m)
    assert np.all(trench.weight == 0) and np.all(trench.depth_m() == 0)


def _no_relief(*_: object) -> float:
    return 0.0


def _steepest(mesh: SphereMesh, water: B, coast: F64, m: Margins) -> float:
    """The steepest slope (m/m) the model intends on a world: the continental slope at the
    shortest length there, its fall's steepest gradient times the slope's 3,360 m. The
    trench's inner wall, half the axis's distance past the shelf edge long, and its flanks
    (3,500 m x sqrt(2/e) / 25 km = 120 m/km) are gentler."""
    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor

    shortest = float(m.slope_m[water & (coast < 2 * mesh.spacing_m)].min())
    d = np.linspace(0.0, 3 * shortest, 3001)
    fall = sea_floor.margin_fall(d, shortest) * (sea_floor.SLOPE_FOOT_M - sea_floor.SHELF_EDGE_M)
    return float(np.gradient(fall, d).max())


def _steps(mesh: SphereMesh, depth: F64, where: B) -> tuple[F64, F64]:
    """Step (m) and length (m) of the mesh edges with both ends in ``where``."""
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    both = where[src] & where[mesh.nbr]
    step = np.abs(depth[src] - depth[mesh.nbr])[both]
    length = np.linalg.norm(mesh.xyz[src] - mesh.xyz[mesh.nbr], axis=1)[both] * mesh.radius_m
    return step, length


def test_slopes_start_gently_and_steepen_and_rises_start_at_the_slopes_foot(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from dataclasses import replace

    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
    from map_maker.terrain.pipeline import planet_sea_margins as margins
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

    # A passive continent whose margins all have the medians' lengths (no noise), built
    # over a plate floor at the slope's foot (no rise) and over one 2 km deeper.
    monkeypatch.setattr(sea_floor, "plate_frame_relief", _no_relief)
    monkeypatch.setattr(margins, "SHELF_SIGMA", (0.0, 0.0))
    monkeypatch.setattr(margins, "SLOPE_SIGMA", 0.0)
    monkeypatch.setattr(margins, "RISE_SIGMA", 0.0)
    mesh = build_mesh(100_000, RADIUS, 6)
    land = mesh.xyz[:, 2] > 0.5
    coast = coast_distance(mesh, land)
    plates = replace(plate_tectonics(mesh, land, coast, SEED), leading=np.zeros(mesh.size))

    def floor(abyss_m: float) -> F64:
        def plate_floor_depth_m(age: F64) -> F64:
            return np.full_like(age, abyss_m)

        monkeypatch.setattr(sea_floor, "plate_floor_depth_m", plate_floor_depth_m)
        return -sea_floor.ocean_floor(mesh, coast, ~land, SEED, 4, None, plates)

    at_foot, deeper = floor(sea_floor.SLOPE_FOOT_M), floor(sea_floor.SLOPE_FOOT_M + 2000.0)
    past = coast - margins.SHELF_KM[0] * 1e3
    length = margins.SLOPE_KM[0] * 1e3

    def median(depth: F64, at: float) -> float:
        return float(np.median(depth[~land & (np.abs(past - at) < 4e3)]))

    # Earth's median depth past the shelf edge starts gentler than one exponential and
    # steepens below (ADR-0189, P2): the fall at a fifth of the slope's length is under
    # half its fall at two fifths (an exponential's is over half), and the slope reaches
    # its foot within three lengths.
    edge = sea_floor.SHELF_EDGE_M
    assert median(at_foot, 0.2 * length) - edge < 0.5 * (median(at_foot, 0.4 * length) - edge)
    assert median(at_foot, 3 * length) > 0.9 * sea_floor.SLOPE_FOOT_M
    # The rise starts at the slope's foot, one slope length past the edge: before it a
    # deeper plate floor changes nothing; beyond it the floor deepens towards it.
    upper = ~land & (past > 0) & (past < 0.9 * length)
    assert np.percentile(np.abs(deeper - at_foot)[upper], 90) < 10
    assert median(deeper, 3 * length) - median(at_foot, 3 * length) > 300


def test_the_sea_floor_has_no_cliff_where_the_trench_meets_the_margin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from dataclasses import replace

    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

    # The test world's continent and island, with the product's plates and every coast
    # leading, so trenches stand off the active coasts that face the plates' motion.
    mesh, land, coast, _ = world()
    water = ~land
    plates = replace(plate_tectonics(mesh, land, coast, SEED), leading=np.ones(mesh.size))
    # The plate frame's own scarps (fracture zones, seamounts) are left out: they are
    # meant to be steep and are tested with the fabric.
    monkeypatch.setattr(sea_floor, "plate_frame_relief", _no_relief)
    margins: list[Margins] = []
    real = sea_floor.continental_margins

    def continental_margins(*args: Any, **kwargs: Any) -> Margins:
        margins.append(real(*args, **kwargs))
        return margins[-1]

    monkeypatch.setattr(sea_floor, "continental_margins", continental_margins)
    depth = np.where(land, 0.0, -sea_floor.ocean_floor(mesh, coast, water, SEED, 4, None, plates))
    m = margins[0]
    trench = coastal_trench(mesh, water, coast, plates, m.kind, m.shelf_m)
    assert trench.weight.max() > 0.9 and np.any(land_part_area(mesh, land)[land] < PART_AREA_M2[0])
    # No step steeper than the steepest slope the model intends. A cliff where the trench
    # was cut off at the land's envelope reached 270-300 m/km here.
    steepest = _steepest(mesh, water, coast, m)
    step, length = _steps(mesh, depth, water & (coast < 450e3))
    assert np.all(step <= steepest * length), (steepest * 1e3, (step / length).max() * 1e3)


def test_the_trench_wall_meets_the_margin_at_the_axis() -> None:
    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
    from map_maker.terrain.pipeline.planet_sea_margins import Trench

    # Landward of the axis the margin becomes the wall; at the axis the wall must equal
    # the margin, or the floor steps there. A larger layer's shelf edge may lie only a few
    # kilometres from the axis (second review of P2: a clamp of the axis to 20 km stepped
    # by 43 m where it lay 10 km past the edge).
    ones = np.ones(2)
    offset = np.array([-1.0, 1.0])
    shelf = np.full(2, sea_floor.SHELF_EDGE_M)
    slope, rise, abyss = 75e3 * ones, 100e3 * ones, 5000.0 * ones
    for axis_past in (2e3, 10e3, 60e3):
        past = axis_past + offset
        margin = sea_floor.margin_depth(past, shelf, slope, rise, abyss)
        floor = margin + sea_floor.trench_relief(
            Trench(ones, offset), past, shelf, slope, rise, abyss, margin
        )
        assert abs(floor[0] - floor[1]) < 1.0, (axis_past, floor)


@pytest.mark.parametrize("nodes", [100_000, 200_000])
def test_the_trench_has_no_step_where_the_nearest_land_changes(nodes: int) -> None:
    # A continent and a small island 300 km off its coast, every coast leading, the plate
    # turning three ways: towards the island, away from it and along the strait. Where
    # the nearest land changes from one to the other, the trench's distance and front
    # switched from one land's to the other's, with steps up to 237 m/km between
    # neighbours (second review of P2).
    mesh = build_mesh(nodes, RADIUS, 6)
    lat = 30.0 - float(np.degrees(300e3 / RADIUS))
    land = (mesh.xyz[:, 2] > 0.5) | _cap(mesh, 0.0, lat, 48e3)
    water = ~land
    coast = coast_distance(mesh, land)
    ones = np.ones(mesh.size)
    steepest = _steepest(mesh, water, coast, continental_margins(mesh, water, coast, ones, SEED))
    for rotation in ([0.0, -1e-8, 0.0], [0.0, 1e-8, 0.0], [0.0, 0.0, 1e-8]):
        plates = cast(Tectonics, SimpleNamespace(
            plate=np.zeros(mesh.size, dtype=np.int64), rotation=np.array([rotation]),
        ))
        trench = coastal_trench(mesh, water, coast, plates, ones, np.full(mesh.size, 20e3))
        depth = trench.depth_m()
        assert depth.max() > 3000
        step, length = _steps(mesh, depth, water)
        assert np.all(step <= steepest * length), (rotation, (step / length).max() * 1e3)


def test_a_trench_off_a_wide_shelf_has_no_step_at_its_reach() -> None:
    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor

    # A leading coast with a shelf authored 300, 400 and 1,000 km wide. The trench's axis
    # lies a shelf width and 110 km out; where that came near the trench's reach, its
    # seaward flank or its inner wall was cut there, a step that kept its size as the
    # mesh refined. A continuous floor's largest step shrinks with the spacing.
    largest: dict[float, list[float]] = {}
    for nodes in (50_000, 200_000):
        mesh = build_mesh(nodes, RADIUS, 6)
        land = mesh.xyz[:, 2] > 0.5
        water = ~land
        coast = coast_distance(mesh, land)
        plates = cast(Tectonics, SimpleNamespace(
            plate=np.zeros(mesh.size, dtype=np.int64), rotation=np.array([[1e-8, 0.0, 0.0]]),
        ))
        ones = np.ones(mesh.size)
        for width_km in (300.0, 400.0, 1000.0):
            width = np.full(mesh.size, width_km * 1e3)
            trench = coastal_trench(mesh, water, coast, plates, ones, width)
            past = np.maximum(coast - width, 0.0)
            shelf = np.where(past > 0, sea_floor.SHELF_EDGE_M, 80.0)
            slope, rise = np.full(mesh.size, 45e3), np.full(mesh.size, 40e3)
            abyss = np.full(mesh.size, 5000.0)
            margin = sea_floor.margin_depth(past, shelf, slope, rise, abyss)
            relief = sea_floor.trench_relief(trench, past, shelf, slope, rise, abyss, margin)
            # About the reach: 450 km from the envelope, here about as far from the coast.
            step, _ = _steps(mesh, relief, water & (coast > 350e3) & (coast < 550e3))
            largest.setdefault(width_km, []).append(float(step.max()))
    for coarse, fine in largest.values():
        assert fine <= 0.7 * coarse + 10.0, largest


def test_the_larger_lands_margins_are_continuous_where_they_are_recomputed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
    from map_maker.terrain.pipeline import planet_sea_margins as margins

    # Each larger layer is recomputed only on the nodes whose nearest coast points include
    # a smaller land part; across the edge of that set it must join the layer below. Just
    # outside the set, the layer's own formula must give the floor the layer holds there,
    # so the floor that stands (the shallowest layer's) does not step at the set's edge.
    # (The margin values themselves may step far offshore, where the nearest coast points
    # switch from one land to another; the floor there is the plate's.)
    calls: list[tuple[tuple[Any, ...], tuple[F64, F64, F64]]] = []
    real = margins.spread_from_coast

    def spread_from_coast(*args: Any) -> tuple[F64, F64, F64]:
        calls.append((args, real(*args)))
        return calls[-1][1]

    monkeypatch.setattr(margins, "spread_from_coast", spread_from_coast)
    mesh = build_mesh(100_000, RADIUS, 6)
    land = mesh.xyz[:, 2] > 0.5
    for lon, radius_m in ((0.0, 48e3), (60.0, 150e3), (180.0, 400e3)):
        land |= _cap(mesh, lon, 30.0 - float(np.degrees((200e3 + radius_m) / RADIUS)), radius_m)
    water = ~land
    coast = coast_distance(mesh, land)
    m = continental_margins(mesh, water, coast, (mesh.xyz[:, 0] > 0).astype(np.float64), SEED)
    assert len(m.larger) == 3 and len(calls) == 4
    nearest_through = np.zeros(mesh.size)
    nearest_through[calls[0][0][1]] = calls[0][1][1]
    abyss = np.full(mesh.size, 5000.0)

    def floor(shelf: F64, slope: F64, rise: F64, layer_coast: F64) -> F64:
        on_shelf = sea_floor._shelf_depth(layer_coast, shelf)  # pyright: ignore[reportPrivateUsage]
        past = np.maximum(layer_coast - shelf, 0.0)
        return sea_floor.margin_depth(past, on_shelf, slope, rise, abyss[: len(past)])

    floors = np.array([floor(*layer) for layer in m.layers(coast)])
    standing = floors.min(axis=0)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    for i, (layer, (args, _)) in enumerate(zip(m.larger, calls[1:], strict=True), start=1):
        redone = np.zeros(mesh.size, dtype=bool)
        redone[layer.nodes] = True
        across = water[src] & water[mesh.nbr] & (redone[src] != redone[mesh.nbr])
        out = np.unique(np.where(redone[src], mesh.nbr, src)[across])
        v, through, _ = real(mesh, out, *args[2:])
        own_coast = coast[out] + np.maximum(through - nearest_through[out], 0.0)
        own = floor(np.exp(v[:, 0]), np.exp(v[:, 1]), np.exp(v[:, 2]), own_coast)
        others = np.delete(floors[:, out], i, axis=0).min(axis=0)
        stands = own <= others
        assert len(out) > 100 and stands.sum() > 20, (len(out), stands.sum())
        assert np.abs(np.minimum(own, others) - standing[out]).max() < 1.0, i


def test_an_island_on_a_continents_wide_shelf_sits_on_the_shelf(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from dataclasses import replace

    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
    from map_maker.terrain.pipeline import planet_sea_margins as margins
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

    # A passive continent with a 300 km shelf and a small island 100 km off its coast,
    # on the shelf. Its own margin is narrow; where both reach, the shallowest floor
    # stands, so the island must not punch a hole into the shelf.
    monkeypatch.setattr(sea_floor, "plate_frame_relief", _no_relief)
    monkeypatch.setattr(margins, "SHELF_KM", (300.0, 300.0))
    monkeypatch.setattr(margins, "SHELF_SIGMA", (0.0, 0.0))
    mesh = build_mesh(100_000, RADIUS, 6)
    continent = mesh.xyz[:, 2] > 0.5
    lat = 30.0 - float(np.degrees(150e3 / RADIUS))
    island = _cap(mesh, 0.0, lat, 48e3)

    def floor(land: B) -> F64:
        coast = coast_distance(mesh, land)
        plates = replace(plate_tectonics(mesh, land, coast, SEED), leading=np.zeros(mesh.size))
        depth = sea_floor.ocean_floor(mesh, coast, ~land, SEED, 4, None, plates)
        return np.where(land, 0.0, -depth)

    alone, with_island = floor(continent), floor(continent | island)
    assert np.any(land_part_area(mesh, continent | island)[island] < PART_AREA_M2[0])
    # 60 to 250 km off the island, on the shelf and past its edge. The floor may differ
    # by what the two coast distances differ (a few percent) where it falls past the edge;
    # a margin taken from the island alone lies about 5 km deeper.
    ring = _cap(mesh, 0.0, lat, 300e3) & ~_cap(mesh, 0.0, lat, 110e3) & ~continent
    deeper = (with_island - alone)[ring]
    assert ring.sum() > 50 and np.median(alone[ring]) < 200
    assert deeper.max() < 500 and np.percentile(deeper, 90) < 50, deeper.max()


def test_an_island_on_a_continents_wide_shelf_gets_no_deep_sea_relief(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from dataclasses import replace

    from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
    from map_maker.terrain.pipeline import planet_sea_margins as margins
    from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

    # The island on the continent's 300 km shelf, now with the plate frame's relief: the
    # fabric, the axial relief, the seamounts and the long wave are drawn by the distance
    # past the shelf edge of the margin that stands, so the shelf about the island stays
    # a shelf. Taken from the island's own narrow margin, they stood on it.
    monkeypatch.setattr(margins, "SHELF_KM", (300.0, 300.0))
    monkeypatch.setattr(margins, "SHELF_SIGMA", (0.0, 0.0))
    mesh = build_mesh(100_000, RADIUS, 6)
    continent = mesh.xyz[:, 2] > 0.5
    lat = 30.0 - float(np.degrees(150e3 / RADIUS))
    island = _cap(mesh, 0.0, lat, 48e3)
    land = continent | island
    coast = coast_distance(mesh, land)
    plates = replace(plate_tectonics(mesh, land, coast, SEED), leading=np.zeros(mesh.size))
    depth = -sea_floor.ocean_floor(mesh, coast, ~land, SEED, 4, None, plates)
    monkeypatch.setattr(sea_floor, "plate_frame_relief", _no_relief)
    plain = -sea_floor.ocean_floor(mesh, coast, ~land, SEED, 4, None, plates)
    # 60 to 250 km off the island, within 250 km of the continent: on its shelf, where the
    # island's own shelf edge lies up to 90 km nearer. The plate frame adds nothing there.
    shelf = (
        ~land & _cap(mesh, 0.0, lat, 300e3) & ~_cap(mesh, 0.0, lat, 110e3)
        & (coast_distance(mesh, continent) < 250e3)
    )
    assert shelf.sum() > 50 and sea_floor.plate_sea_floor_age_myr(
        mesh, ~land, coast, plates, SEED
    ) is not None
    assert np.abs(depth - plain)[shelf].max() < 1.0, np.abs(depth - plain)[shelf].max()
    assert depth[shelf].max() <= sea_floor.SHELF_EDGE_M, depth[shelf].max()
