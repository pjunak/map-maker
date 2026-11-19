# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Instances on nested world-fixed cells (ADR-0169) and the maps that draw them."""

from itertools import pairwise

import numpy as np
import pytest
from scipy.spatial import KDTree

from map_maker.terrain.pipeline import planet_instances as inst
from map_maker.terrain.pipeline.planet_grid import face_angles
from map_maker.terrain.pipeline.planet_patch import inverse_aeqd

R = 6.0e6
SYMBOLS = inst.Stream("symbols.test", 22)
# Places on the cube: near a face centre, on a face edge (two faces) and at a corner
# (three faces), where cells are largest, mid-sized and smallest.
PLACES = {"centre": (3.0, 2.0), "edge": (45.0, 0.0), "corner": (45.0, 35.2644)}


def _unit(lon: float, lat: float) -> np.ndarray:
    return inverse_aeqd(np.zeros(1), np.zeros(1), lon, lat, 1.0)[0]


def _moved(lon: float, lat: float, north_m: float) -> tuple[float, float]:
    """The place ``north_m`` north of (lon, lat), as longitude and latitude."""
    x, y, z = inverse_aeqd(np.zeros(1), np.array([north_m]), lon, lat, R)[0]
    return float(np.degrees(np.arctan2(y, x))), float(np.degrees(np.arcsin(z)))


def _shown(stream: inst.Stream, density: float, centre: np.ndarray, radius_m: float):
    found = inst.instances(stream, 7, R, density, centre, radius_m)
    return found.take(found.shows(density))


def _within(points: inst.Points, centres: tuple[np.ndarray, ...], radius_m: float):
    """Identity and position of the points within ``radius_m`` of every centre."""
    both = np.ones(len(points), dtype=bool)
    for centre in centres:
        both &= points.xyz @ centre >= np.cos(radius_m / R)
    return dict(zip(points.ident[both].tolist(), points.xyz[both], strict=True))


@pytest.mark.parametrize("place", ["centre", "corner"])
def test_overlapping_maps_find_the_same_instances(place: str) -> None:
    lon, lat = PLACES[place]
    a = _unit(lon, lat)
    b = inverse_aeqd(np.array([250.0]), np.array([180.0]), lon, lat, R)[0]
    for stream, density, radius in ((inst.TREES, 150e-4, 300.0), (SYMBOLS, 1 / 15.0**2, 600.0)):
        first, second = _shown(stream, density, a, radius), _shown(stream, density, b, radius)
        one, two = _within(first, (a, b), radius - 1), _within(second, (a, b), radius - 1)
        assert len(one) > 300 and one.keys() == two.keys()
        assert max(np.abs(one[k] - two[k]).max() for k in one) == 0.0
        if place == "corner":
            assert len(np.unique(face_angles(first.xyz)[0])) == 3


def test_a_coarser_zoom_shows_a_part_of_a_finer_ones_instances() -> None:
    centre = _unit(*PLACES["centre"])
    density = 150e-4
    found = inst.instances(inst.TREES, 7, R, density, centre, 600.0)
    fine = set(found.ident[found.shows(density)].tolist())
    for budget in (4.0**-4, 4.0**-2, 0.3):
        coarse = set(found.ident[found.shows(budget * density)].tolist())
        assert coarse <= fine
        assert abs(len(coarse) / len(fine) - budget) < 0.15 * budget + 2 / len(fine)
    # Symbols of maps a third as fine are found on coarser levels and among the finer
    # map's (the budget is one symbol per spacing squared).
    shown: list[tuple[set[int], int]] = []
    for spacing in (360.0, 120.0, 40.0):
        points = _shown(SYMBOLS, 1 / spacing**2, centre, 3000.0)
        shown.append((set(points.ident.tolist()), inst.level_for(SYMBOLS, 1 / spacing**2, R)))
    for (coarse, coarse_level), (fine, fine_level) in pairwise(shown):
        assert coarse_level < fine_level and coarse <= fine
        assert abs(len(coarse) / len(fine) - 1 / 9) < 0.02


@pytest.mark.parametrize("place", sorted(PLACES))
def test_instances_keep_the_asked_density_wherever_cells_shrink(place: str) -> None:
    centre = _unit(*PLACES[place])
    radius = 900.0
    area_ha = np.pi * radius**2 / 1e4
    found = inst.instances(inst.TREES, 7, R, 300e-4, centre, radius)
    # Kept / asked within the prototype's error (0.984-1.009 over these places),
    # widened by the count's own spread at 20 trees a hectare (about 1.7 %).
    for per_ha, tolerance in ((20.0, 0.05), (150.0, 0.025), (300.0, 0.025)):
        ratio = found.shows(per_ha / 1e4).sum() / (per_ha * area_ha)
        assert abs(ratio - 1) < tolerance, (per_ha, ratio)
    symbols = inst.instances(SYMBOLS, 7, R, 1 / 20.0**2, centre, 2000.0)
    for share in (1.0, 0.3):
        ratio = symbols.shows(share / 20.0**2).sum() / (share * np.pi * 2000.0**2 / 400)
        assert abs(ratio - 1) < 0.02


def test_trees_keep_their_gap_and_the_gap_keeps_low_and_high_ranks_alike() -> None:
    centre = _unit(*PLACES["edge"])
    found = inst.instances(inst.TREES, 7, R, 300e-4, centre, 400.0)
    kept = found.take(found.kept)
    nearest = KDTree(kept.xyz * R).query(kept.xyz * R, k=2)[0][:, 1]
    assert nearest.min() >= inst.TREES.gap_m - 1e-6
    # Crowding orders by its own hash: kept and dropped candidates have like marks,
    # so thinning the survivors gives the density asked of them.
    marks = found.rank / 4.0 ** (found.first - 1)
    assert abs(np.median(marks[found.kept]) - np.median(marks[~found.kept])) < 0.1
    curve = inst.gap_survival(np.linspace(0, 3, 31))
    assert curve[0] == 1.0 and np.all(np.diff(curve) < 0)
    # The densest stand drawn (300 a hectare) fits where cells are largest, at a face centre.
    largest = inst.cell_edge_m(inst.TREES.level, R) ** 2
    assert inst.gap_survival(np.array([9 / largest]))[0] / largest > 300e-4


def test_instances_belong_to_the_world_seed_and_repeat() -> None:
    centre = _unit(*PLACES["centre"])
    first = inst.instances(inst.TREES, 7, R, 200e-4, centre, 200.0)
    again = inst.instances(inst.TREES, 7, R, 200e-4, centre, 200.0)
    other = inst.instances(inst.TREES, 8, R, 200e-4, centre, 200.0)
    assert np.array_equal(first.ident, again.ident) and np.array_equal(first.xyz, again.xyz)
    assert np.array_equal(first.shows(200e-4), again.shows(200e-4))
    assert not np.array_equal(first.xyz[:100], other.xyz[:100])
    assert len(np.unique(first.ident)) == len(first)
    with pytest.raises(ValueError):
        inst.Stream("bad", inst.MAX_LEVEL + 1)
    with pytest.raises(ValueError):
        first.hashed(inst.OWN_HASHES - 1)


def test_symbol_points_are_world_fixed_on_window_and_world_maps() -> None:
    from map_maker.terrain.adapters.map_instances import window_places, world_places
    from map_maker.terrain.adapters.map_parchment import SymbolPoints

    lon, lat = PLACES["centre"]
    radius, pixels, shift = 20e3, 400, 60
    a = window_places(7, (lon, lat), radius, pixels, R)("tree", 6.0)
    b = window_places(7, _moved(lon, lat, shift * 2 * radius / pixels), radius, pixels, R)(
        "tree", 6.0
    )

    # B's plane is A's moved by whole pixels (to a millimetre: the planes' arccos
    # loses digits near their centres). Points are compared in A's pixels, about its
    # centre; B's centre is ``shift`` rows up.
    def shared(points: SymbolPoints, rows_down: float) -> tuple[np.ndarray, np.ndarray]:
        column, row = points.column - pixels / 2, points.row + rows_down - pixels / 2
        inner = (np.hypot(column, row) < 150) & (np.hypot(column, row + shift) < 150)
        return np.column_stack((column[inner], row[inner])), points.share[inner]

    (at_a, share_a), (at_b, share_b) = shared(a, 0.0), shared(b, -shift)
    gap, match = KDTree(at_a).query(at_b)
    assert len(at_a) == len(at_b) > 1000 and len(np.unique(match)) == len(at_b)
    assert gap.max() < 1e-3 and np.array_equal(share_a[match], share_b)
    # A map twice the radius draws its symbols among this map's places: the same world
    # point lies half as far from the centre in its pixels.
    coarse = window_places(7, (lon, lat), 2 * radius, pixels, R)("tree", 6.0)
    shown = (coarse.share < 1) & (
        np.hypot(coarse.column - pixels / 2, coarse.row - pixels / 2) < pixels / 4 - 2
    )
    at_fine = np.column_stack(
        (2 * coarse.column[shown] - pixels / 2, 2 * coarse.row[shown] - pixels / 2)
    )
    gap, match = KDTree(np.column_stack((a.column, a.row))).query(at_fine)
    assert shown.sum() > 100 and gap.max() < 1e-3 and np.all(a.share[match] < 1)
    # The world map: one symbol per spacing squared of pixels below 60 degrees.
    rows, columns = 512, 1024
    found = world_places(7, R, (rows, columns), 0.0)("tree", 8.0)
    band = np.abs(found.row - rows / 2) < rows / 12
    per_pixel = (found.share[band] < 1).sum() / (columns * rows / 6)
    assert abs(per_pixel * 64 - 1) < 0.05
    assert np.all((found.column >= 0) & (found.column < columns))


def test_single_trees_cover_the_ground_as_the_tree_cover_says_in_every_window() -> None:
    from map_maker.terrain.adapters.map_instances import draws_trees, window_trees

    lon, lat = PLACES["edge"]
    radius, pixels, shift = 300.0, 600, 100
    pixel_m = 2 * radius / pixels
    cover = np.full((pixels, pixels), 0.6)
    cover[:, : pixels // 3] = 0.15
    a = window_trees(7, (lon, lat), radius, cover, R)
    offset = (np.arange(pixels) + 0.5 - pixels / 2) * pixel_m
    dx, dy = np.meshgrid(offset, -offset)
    inner = np.hypot(dx, dy) < radius - 10
    sparse, dense = slice(20, pixels // 3 - 20), slice(pixels // 3 + 20, -20)
    for columns, share in ((sparse, 0.15), (dense, 0.6)):
        found = a.crown[:, columns][inner[:, columns]].mean()
        assert abs(found - share) < 0.05, (share, found)
    # A window 100 pixels north draws the same crowns on the shared ground, to the
    # millimetre its plane agrees with this one's.
    b = window_trees(7, _moved(lon, lat, shift * pixel_m), radius, np.roll(cover, shift, 0), R)
    clear = np.hypot(dx, dy) < radius - 15
    clear &= np.hypot(dx, dy + shift * pixel_m) < radius - 15
    assert clear.sum() > 50_000
    assert np.abs(b.crown - np.roll(a.crown, shift, axis=0))[clear].max() < 0.01
    assert draws_trees(4.4, True) and not draws_trees(4.4, False) and not draws_trees(8.0, True)
