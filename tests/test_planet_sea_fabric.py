# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""The deep sea floor drawn in the plates' frame (ADR-0189), on synthetic spheres."""

from functools import cache

import numpy as np
from numpy.typing import NDArray

from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_fabric import (
    FABRIC_GAIN,
    FABRIC_RMS_M,
    MAX_SEA_FLOOR_AGE_MYR,
    SEAMOUNT_H_M,
    SEAMOUNT_PER_1E6_KM2,
    TRACE_SPACING_M,
    TRANSFORM_OFFSET_M,
    RidgeFrame,
    axial_relief,
    fabric_amplitude,
    fabric_unit,
    plate_frame_relief,
    ridge_frame,
    seamounts,
    trace_field,
)
from map_maker.terrain.pipeline.planet_sea_floor import (
    RIDGE_COAST_CLEARANCE_M,
    plate_sea_floor_age_myr,
)
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, plate_tectonics

type F64 = NDArray[np.float64]

FORCING_SEED, SEA_SEED = 3, 4
RADIUS = 2.0e6
POLE = np.array([0.6, 0.0, 0.8])
HALF_RATE = 0.01  # m/yr: 100 Myr at 1,000 km from the ridge


@cache
def two_plates() -> tuple[SphereMesh, RidgeFrame]:
    """One ridge pair about POLE: the ridge is the great circle through the pole in the
    plane y = 0, opening at 50 mm/yr full rate."""
    mesh = build_mesh(40_000, RADIUS, 6)
    signed = RADIUS * np.arcsin(np.clip(mesh.xyz[:, 1], -1, 1))
    n = mesh.size
    frame = ridge_frame(
        mesh.xyz, RADIUS, np.tile(POLE, (n, 1)), np.ones(n), signed, np.full(n, 0.05),
        HALF_RATE, FORCING_SEED,
    )
    return mesh, frame


def grid_frame(rate_m_yr: F64, step_m: float = 2e3) -> tuple[RidgeFrame, int]:
    """A frame on a fine grid of across 200-1,200 km by 3,000 km along, far from the pole
    (so flow lines are nearly straight), one pair; and the length of one profile."""
    radius = 6.0e6
    along = radius * np.pi / 2 + np.arange(-1500e3, 1500e3, step_m)
    across = np.arange(200e3, 1200e3, 25e3)
    a, s = (x.ravel() for x in np.meshgrid(across, along, indexing="ij"))
    n = len(a)
    rate = np.broadcast_to(rate_m_yr, (n,)).astype(np.float64)
    frame = RidgeFrame(
        a / HALF_RATE / 1e6, a, s, rate, np.ones(n), np.zeros(n), np.full(n, 150e3),
        np.zeros(n, dtype=bool), np.zeros(n), np.tile([0.0, 0.0, 1.0], (n, 1)),
    )
    return frame, len(along)


def test_fracture_zones_lie_on_small_circles_and_step_the_age_by_the_offsets() -> None:
    mesh, frame = two_plates()
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    cut = frame.segment[src] != frame.segment[mesh.nbr]
    middle = mesh.xyz[src[cut]] + mesh.xyz[mesh.nbr[cut]]
    middle /= np.linalg.norm(middle, axis=1)[:, None]
    colatitude = RADIUS * np.arccos(np.clip(middle @ POLE, -1, 1))
    edge = np.maximum(frame.segment[src[cut]], frame.segment[mesh.nbr[cut]])
    edges = np.unique(edge)
    assert len(edges) > 10
    for b in edges:
        # Every edge is one small circle about the pair's pole, to within the mesh.
        assert np.std(colatitude[edge == b]) < 0.5 * mesh.spacing_m
    # Each segment's axis shifts by one offset, and the age steps by the offsets'
    # difference over the half rate where the segments meet on a flank.
    offset = RADIUS * np.arcsin(np.clip(mesh.xyz[:, 1], -1, 1)) - frame.across_m
    shift = {}
    for k in np.unique(frame.segment):
        mine = offset[frame.segment == k]
        assert np.ptp(mine) < 1e-6
        shift[k] = mine[0]
    flank = cut & (frame.across_m[src] > 100e3) & (frame.across_m[mesh.nbr] > 100e3)
    flank &= np.maximum(frame.age_myr[src], frame.age_myr[mesh.nbr]) < MAX_SEA_FLOOR_AGE_MYR
    i, j = src[flank], mesh.nbr[flank]
    signed = RADIUS * np.arcsin(np.clip(mesh.xyz[:, 1], -1, 1))
    step = (frame.age_myr[i] - frame.age_myr[j]) * HALF_RATE * 1e6 - (signed[i] - signed[j])
    expected = np.array(
        [shift[b] - shift[a] for a, b in zip(frame.segment[i], frame.segment[j], strict=True)]
    )
    assert len(step) > 50 and np.allclose(step, expected, atol=1e-3)
    assert frame.jump.max() > 0.5


@cache
def plates_frame() -> tuple[
    SphereMesh, NDArray[np.bool_], Tectonics, RidgeFrame, NDArray[np.int64], NDArray[np.int64]
]:
    """The ridge frame of a small planet's own plates (two polar caps of land, an ocean
    between them), and its ridge-boundary edges: neighbours on two plates, both on an
    opening boundary under the sea clear of the coast."""
    mesh = build_mesh(40_000, RADIUS, 6)
    land = np.abs(mesh.xyz[:, 2]) > 0.6
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, FORCING_SEED)
    frame = plate_sea_floor_age_myr(mesh, ~land, coast, plates, FORCING_SEED)
    assert frame is not None
    ridge = (
        ~land & (coast > RIDGE_COAST_CLEARANCE_M) & (plates.convergence < -0.005)
        & (plates.boundary_m < 0.75 * mesh.spacing_m)
    )
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    edge = ridge[src] & ridge[mesh.nbr] & (plates.plate[src] != plates.plate[mesh.nbr])
    assert edge.sum() > 500
    return mesh, ~land, plates, frame, src[edge], mesh.nbr[edge]


def test_both_flanks_of_a_ridge_share_its_pair_and_lie_on_either_side_of_its_axis() -> None:
    _, water, plates, frame, a, b = plates_frame()
    # One pair across the boundary (the few others meet a third plate's boundary).
    assert np.mean(frame.pair[a] == frame.pair[b]) > 0.9
    # Beyond the offsets' reach the ridge plate's flank is on the positive side of the
    # axis and every other node on the negative side; nearly every pair has both.
    beyond = water & (np.abs(frame.across_m) > TRANSFORM_OFFSET_M)
    pair = frame.pair.astype(np.int64)
    ridge_plate = plates.plate == pair // 64
    assert np.all(np.sign(frame.across_m[beyond]) == np.where(ridge_plate[beyond], 1.0, -1.0))
    pairs, count = np.unique(pair[a], return_counts=True)
    flanks = np.array([
        min((beyond & (pair == p) & ridge_plate).sum(), (beyond & (pair == p) & ~ridge_plate).sum())
        for p in pairs
    ])
    assert np.sum(count[flanks >= 20]) > 0.9 * np.sum(count)


def test_a_fracture_zone_continues_across_the_ridge_along_its_flow_line() -> None:
    mesh, _, _, frame, a, b = plates_frame()
    # Either side of the axis a node is in the same segment, at the same pole coordinate,
    # but where a segment's edge runs between the two.
    clear = np.minimum(frame.edge_m[a], frame.edge_m[b]) > mesh.spacing_m
    assert clear.sum() > 300
    assert np.mean(frame.segment[a][clear] == frame.segment[b][clear]) > 0.95
    assert np.median(np.abs(frame.along_m[a] - frame.along_m[b])) < mesh.spacing_m


def test_every_segment_has_floor_of_zero_age_on_one_side_of_its_boundary() -> None:
    mesh, water, plates, frame, a, _ = plates_frame()
    # Zero age is a sign change of ``across_m`` between neighbours of one segment.
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    j = mesh.nbr
    same = water[src] & water[j] & (frame.pair[src] == frame.pair[j])
    same &= frame.segment[src] == frame.segment[j]
    zero = same & (np.sign(frame.across_m[src]) != np.sign(frame.across_m[j]))
    ridge_plate = plates.plate == frame.pair.astype(np.int64) // 64
    key = frame.pair * 1e6 + frame.segment
    on_ridge_plate = set(key[src[zero & ridge_plate[src] & ridge_plate[j]]])
    on_far_plate = set(key[src[zero & ~ridge_plate[src] & ~ridge_plate[j]]])
    anywhere = set(key[src[zero]])
    # Never on both plates; along nearly all the ridge (by its edges), on one of them or
    # at the boundary itself. The rest are slivers where a third plate's pair takes over.
    assert not on_ridge_plate & on_far_plate
    at_ridge = key[a]
    assert np.mean([k in anywhere for k in at_ridge]) > 0.95


def test_the_fabric_is_stronger_on_slow_ridges_as_earths_is() -> None:
    # Two pairs side by side on young floor (under 60 Myr), one at the Mid-Atlantic
    # Ridge's full rate and one at the East Pacific Rise's, scaled together. One seed's
    # rough and smooth patches move a pair's rms by up to about 20 %; over five seeds
    # the median meets Earth's band rms by rate.
    radius = 6.0e6
    along = radius * np.pi / 2 + np.arange(-3000e3, 3000e3, 10e3)
    across = np.arange(-600e3, 600e3, 10e3)
    a, s = (x.ravel() for x in np.meshgrid(across, along, indexing="ij"))
    n = len(a)
    pair = np.where(s < radius * np.pi / 2, 1.0, 2.0)
    rate = np.where(pair == 1.0, 0.034, 0.154)
    frame = RidgeFrame(
        np.abs(a) / HALF_RATE / 1e6, a, s, rate, pair, np.zeros(n), np.full(n, 150e3),
        np.zeros(n, dtype=bool), np.zeros(n), np.tile([0.0, 0.0, 1.0], (n, 1)),
    )
    rms = []
    for seed in range(SEA_SEED, SEA_SEED + 5):
        unit, _ = fabric_unit(frame, radius, 12e3, np.ones(n, dtype=bool), seed)
        fabric = fabric_amplitude(rate) * unit
        rms.append([float(np.std(fabric[pair == p])) for p in (1.0, 2.0)])
    slow, fast = np.median(rms, axis=0)
    assert abs(slow / FABRIC_RMS_M[0] - 1) < 0.15 and abs(fast / FABRIC_RMS_M[1] - 1) < 0.15
    assert all(x > y for x, y in rms)
    assert np.all(np.diff(fabric_amplitude(np.array([0.02, 0.034, 0.07, 0.154, 0.2]))) <= 0)


def test_the_trace_field_is_continuous_and_spaced_as_its_constant() -> None:
    for spacing_m in (12e3, 35e3):
        jumps = []
        for step in (1e3, 0.5e3):
            frame, length = grid_frame(np.array(0.034), step_m=step)
            field, _, _ = trace_field(frame, 6.0e6, spacing_m, SEA_SEED)
            lines = field.reshape(-1, length)
            jumps.append(float(np.abs(np.diff(lines, axis=1)).max() / np.std(field)))
        # No step anywhere: halving the sample step halves the largest change.
        assert jumps[1] < 0.6 * jumps[0], (spacing_m, jumps)
    # Troughs deeper than half the field's rms, along each flow-normal profile.
    frame, length = grid_frame(np.array(0.034), step_m=2e3)
    field, _, _ = trace_field(frame, 6.0e6, 12e3, SEA_SEED)
    gaps = []
    for line in field.reshape(-1, length):
        middle = line[1:-1]
        peak = (middle > line[:-2]) & (middle >= line[2:]) & (middle > 0.5 * np.std(line))
        gaps.extend(np.diff(np.flatnonzero(peak)) * 2e3)
    spacing = float(np.median(gaps))
    assert TRACE_SPACING_M[0] / 1.6 < spacing < 1.6 * TRACE_SPACING_M[0], spacing


def test_the_axis_is_a_valley_on_slow_ridges_and_a_high_on_fast_ones() -> None:
    rates = np.array([0.015, 0.025, 0.03, 0.09, 0.12, 0.15])
    n = len(rates)
    frame = RidgeFrame(
        np.zeros(n), np.zeros(n), np.linspace(1e6, 2e6, n), rates, np.ones(n), np.zeros(n),
        np.full(n, 150e3), np.zeros(n, dtype=bool), np.zeros(n), np.tile([0.0, 0.0, 1.0], (n, 1)),
    )
    axis = axial_relief(frame, 12e3, np.full(n, 1e6), SEA_SEED)
    assert np.all(axis[rates <= 0.03] > 500) and np.all(axis[rates >= 0.09] < -100)


def test_seamounts_have_earths_count_and_heights() -> None:
    mesh, frame = two_plates()
    far = np.ones(mesh.size, dtype=bool)
    height, centres, peaks = seamounts(mesh, frame, far, far, SEA_SEED)
    expected = mesh.area_m2.sum() / 1e12 * SEAMOUNT_PER_1E6_KM2
    assert abs(len(centres) / expected - 1) < 0.2
    low, high = SEAMOUNT_H_M
    assert peaks.min() >= 0.3 * low and peaks.max() <= 1.4 * high
    assert 0 < height.max() <= peaks.max() + 1e-9 and np.all(height >= 0)
    # The same edifices again for the same seed, none outside the far sea.
    again, _, _ = seamounts(mesh, frame, far, far, SEA_SEED)
    assert np.array_equal(again, height)
    some = mesh.xyz[:, 2] > 0
    part, _, _ = seamounts(mesh, frame, far, some, SEA_SEED)
    assert np.all(part[~some] == 0)


def test_a_wider_shelf_moves_no_seamount_elsewhere() -> None:
    mesh, frame = two_plates()
    water = np.ones(mesh.size, dtype=bool)
    spot = np.array([0.0, 1.0, 0.0])
    under = mesh.xyz @ spot > np.cos(600e3 / RADIUS)
    _, before, peaks = seamounts(mesh, frame, water, water, SEA_SEED)
    _, after, after_peaks = seamounts(mesh, frame, water, water & ~under, SEA_SEED)
    # What stood under the new shelf is gone and every other edifice is as it was.
    nearest = np.argmax(before @ mesh.xyz.T, axis=1)
    stays = ~under[nearest]
    assert 0 < (~stays).sum() < 0.1 * len(before)
    assert np.array_equal(after, before[stays])
    assert np.array_equal(after_peaks, peaks[stays])


def test_old_passive_floor_near_land_is_flat_and_young_open_floor_is_not() -> None:
    mesh, frame = two_plates()
    land = mesh.xyz[:, 2] > 0.85
    water = ~land
    coast = coast_distance(mesh, land)
    sigma = FABRIC_GAIN * fabric_amplitude(frame.rate_m_yr)
    ones = np.ones(mesh.size)
    relief = plate_frame_relief(
        frame, mesh, water, coast, coast, np.zeros(mesh.size), sigma, ones, ones, ones, SEA_SEED
    )
    # Flat: within 15 m of the median of its neighbours.
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    order = np.argsort(src, kind="stable")
    neighbours = np.split(relief[mesh.nbr[order]], np.cumsum(np.diff(mesh.ptr))[:-1])
    flat = np.abs(relief - np.array([np.median(x) for x in neighbours])) < 15.0
    old = water & (frame.age_myr > 100) & (coast > 300e3) & (coast < 1200e3)
    young = water & (frame.age_myr < 20) & (coast > 2200e3)
    assert old.sum() > 300 and young.sum() > 300
    # Over sea seeds the young share is 0.08 to 0.10, the old share 0.50 and more.
    assert flat[old].mean() >= 0.2 and flat[young].mean() < 0.11
    # The same floor again for the same seeds, another for another sea seed.
    args = (frame, mesh, water, coast, coast, np.zeros(mesh.size), sigma, ones, ones, ones)
    assert np.array_equal(plate_frame_relief(*args, SEA_SEED), relief)
    assert not np.array_equal(plate_frame_relief(*args, SEA_SEED + 1), relief)
    assert np.all(relief[land] == 0)
