# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Ridge-born ocean plateaus: provinces of massifs laid out in the ridge frame."""

from functools import cache

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_fabric import RidgeFrame, ridge_frame
from map_maker.terrain.pipeline.planet_sea_features import (
    PLATEAU_AGE_MYR,
    PLATEAU_COAST_M,
    PLATEAU_PER_M2,
    PLATEAU_WALK_STEP_M,
    PlateauHalf,
    ocean_plateaus,
)
from map_maker.terrain.pipeline.planet_sea_margins import PART_SLOPE, SLOPE_RANGE_KM

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

SEED, SEA_SEED = 3, 4
RADIUS = 6.0e6


@cache
def world(nodes: int = 40_000) -> tuple[SphereMesh, B, F64, RidgeFrame, F64]:
    """An ocean spreading from a ridge along the meridian 0 about the polar axis (flow
    lines are parallels), at 0.08 m/yr each side; land over both poles and about the
    meridian 180. Returns the mesh, land, coast distance, ridge frame and the floor."""
    mesh = build_mesh(nodes, RADIUS, 6)
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    lat = np.arcsin(np.clip(mesh.xyz[:, 2], -1, 1))
    land = (np.abs(lat) > 1.2) | (np.cos(lon) < -0.8)
    coast = coast_distance(mesh, land)
    pole = np.tile([0.0, 0.0, 1.0], (mesh.size, 1))
    signed = RADIUS * np.cos(lat) * lon
    frame = ridge_frame(
        mesh.xyz, RADIUS, pole, np.zeros(mesh.size), signed, np.full(mesh.size, 0.16), 0.08,
        SEED,
    )
    depth = np.where(land, 0.0, sea_floor.plate_floor_depth_m(frame.age_myr))
    return mesh, land, coast, frame, depth


@cache
def drawn_world(kind: str, nodes: int = 40_000) -> tuple[SphereMesh, B, F64, RidgeFrame, F64]:
    """A frame built by hand, as a drawn world's can be, about the polar axis (flow lines
    are parallels), with one pair and land as in ``world``. ``seam``: the axis on the
    meridian 0, and past longitude 1.2 rad the side changes while the age runs on, as where
    the pair's two plates meet away from their ridge. ``oblique``: the axis on lon = lat,
    oblique to the flow, and ``across_m`` half the distance along the flow from it."""
    mesh = build_mesh(nodes, RADIUS, 6)
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    lat = np.arcsin(np.clip(mesh.xyz[:, 2], -1, 1))
    land = (np.abs(lat) > 1.2) | (np.cos(lon) < -0.8)
    if kind == "seam":
        across, half_rate = RADIUS * np.cos(lat) * lon * np.where(lon > 1.2, -1, 1), 0.08
    else:
        across, half_rate = 0.5 * RADIUS * np.cos(lat) * (lon - lat), 0.03
    zeros = np.zeros(mesh.size)
    age = np.minimum(np.abs(across) / half_rate / 1e6, 200.0)
    frame = RidgeFrame(
        age, across, zeros, np.full(mesh.size, 2 * half_rate), zeros, zeros, zeros,
        np.zeros(mesh.size, dtype=np.bool_), zeros, np.tile([0.0, 0.0, 1.0], (mesh.size, 1)),
    )
    depth = np.where(land, 0.0, sea_floor.plate_floor_depth_m(age))
    return mesh, land, coast_distance(mesh, land), frame, depth


def steepest_floor() -> float:
    """The steepest slope the sea floor intends (m/m): the continental slope at its
    shortest length, a small island's (6 km), 412 m/km."""
    shortest = SLOPE_RANGE_KM[0] * 1e3 * PART_SLOPE
    d = np.linspace(0.0, 3 * shortest, 3001)
    fall = sea_floor.margin_fall(d, shortest) * (sea_floor.SLOPE_FOOT_M - sea_floor.SHELF_EDGE_M)
    return float(np.gradient(fall, d).max())


def plateaus(
    nodes: int = 40_000, sea_seed: int = SEA_SEED, kept: float = 1.0
) -> tuple[F64, tuple[PlateauHalf, ...]]:
    mesh, land, coast, frame, depth = world(nodes)
    return ocean_plateaus(
        mesh, ~land, depth, frame, coast, np.full(mesh.size, kept), sea_seed
    )


def test_plateaus_are_born_at_the_ridge_with_halves_on_either_side_of_its_axis() -> None:
    mesh, land, coast, frame, depth = world()
    water = ~land
    lifted, halves = plateaus()
    age = frame.age_myr
    eligible = (
        water & (coast > PLATEAU_COAST_M) & (age >= PLATEAU_AGE_MYR[0]) & (age < PLATEAU_AGE_MYR[1])
    )
    # Earth's density over the eligible sea, its fraction drawn.
    expected = PLATEAU_PER_M2 * mesh.area_m2[eligible].sum()
    provinces = {h.province for h in halves}
    assert expected > 5 and int(expected) <= len(provinces) <= int(expected) + 1
    tree = KDTree(mesh.xyz)
    first = {h.province: h for h in halves if not h.conjugate}
    assert len(first) == len(provinces)
    for half in halves:
        # Every half stands far from land, on one side of its axis only.
        at = int(tree.query(half.centre)[1])
        assert coast[at] > PLATEAU_COAST_M and len(half.nodes) > 20
        assert half.side * frame.across_m[at] > 0
        assert np.all(half.side * frame.across_m[half.nodes] >= 0)
        if not half.conjugate:
            # Born on old floor: the province's centre is eligible.
            assert eligible[at]
            continue
        # A conjugate lies across the axis from its province, as far from it.
        other = first[half.province]
        assert half.side == -other.side
        there = int(tree.query(other.centre)[1])
        assert abs(abs(frame.across_m[at]) - abs(frame.across_m[there])) < 400e3
    assert any(h.conjugate for h in halves)
    # Plateaus lift the floor and never deepen it; land is untouched.
    assert np.all(lifted <= depth) and np.array_equal(lifted[land], depth[land])
    raised = (depth - lifted) > 1000
    assert raised.sum() > 200


def test_the_same_seed_draws_the_same_provinces_and_another_seed_others() -> None:
    lifted, halves = plateaus()
    again, same = plateaus()
    assert np.array_equal(again, lifted)
    assert [h.centre.tolist() for h in same] == [h.centre.tolist() for h in halves]
    other, others = plateaus(sea_seed=SEA_SEED + 1)
    assert not np.array_equal(other, lifted)
    assert {tuple(h.centre) for h in others}.isdisjoint({tuple(h.centre) for h in halves})


def test_plateaus_stand_in_the_same_places_on_every_mesh() -> None:
    halves, raised = [], []
    for nodes in (40_000, 90_000):
        mesh, _, _, _, depth = world(nodes)
        lifted, these = plateaus(nodes)
        halves.append({tuple(h.centre): h for h in these if not h.conjugate})
        raised.append((mesh, (depth - lifted) > 300))
    # Each province draws from its own stream: a draw one mesh keeps and the other
    # refuses at a gate's edge changes that province only (and the count's last).
    shared = halves[0].keys() & halves[1].keys()
    assert len(shared) >= 5 and len(shared) >= max(map(len, halves)) - 1
    # A shared province's first half lifts the same ground on both meshes, within a node.
    spacing = float(np.sqrt(raised[0][0].area_m2.mean()))
    for centre in shared:
        points = []
        for (mesh, up), by_centre in zip(raised, halves, strict=True):
            nodes = by_centre[centre].nodes
            points.append(mesh.xyz[nodes[up[nodes]]])
        coarse, fine = points
        assert len(coarse) > 10
        for here, there in ((fine, coarse), (coarse, fine)):
            apart = KDTree(there).query(here)[0] * RADIUS
            assert np.quantile(apart, 0.99) < 1.5 * spacing


def test_a_sea_area_that_keeps_no_structure_and_a_world_without_a_ridge_get_none() -> None:
    mesh, land, coast, _, depth = world()
    flat, _ = plateaus(kept=0.0)
    assert np.array_equal(flat, depth)
    half, _ = plateaus(kept=0.5)
    full, _ = plateaus()
    assert np.allclose(depth - half, 0.5 * (depth - full))
    none, halves = ocean_plateaus(
        mesh, ~land, depth, None, coast, np.ones(mesh.size), SEA_SEED
    )
    assert np.array_equal(none, depth) and halves == ()


def test_plateau_flanks_are_no_steeper_than_the_floor_allows() -> None:
    nodes = 90_000
    mesh, land, _, _, depth = world(nodes)
    lifted, _ = plateaus(nodes)
    water = ~land
    steepest = steepest_floor()
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    both = water[src] & water[mesh.nbr] & (lifted[src] != depth[src])
    step = np.abs(lifted[src] - lifted[mesh.nbr])[both] / mesh.length_m[both]
    assert both.sum() > 1000 and step.max() <= steepest, (step.max() * 1e3, steepest * 1e3)


def test_a_half_fades_out_towards_the_other_side_of_its_pair_at_a_seam_and_the_axis() -> None:
    mesh, land, coast, frame, depth = drawn_world("seam")
    water = ~land
    spacing = float(np.sqrt(mesh.area_m2.mean()))
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    from_seam = RADIUS * np.sqrt(1 - mesh.xyz[:, 2] ** 2) * np.abs(lon - 1.2)
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    sign = np.sign(frame.across_m)
    across_seam = water[src] & water[mesh.nbr] & (sign[src] != sign[mesh.nbr])
    across_seam &= from_seam[src] < 2 * spacing
    assert across_seam.sum() > 20
    beside = past = 0
    for sea_seed in range(SEA_SEED, SEA_SEED + 4):
        lifted, halves = ocean_plateaus(
            mesh, water, depth, frame, coast, np.ones(mesh.size), sea_seed
        )
        lift = depth - lifted
        for half in halves:
            assert np.all(half.side * frame.across_m[half.nodes] >= 0)
        # A seam is not an axis: a province past it (whose flow line meets the seam before
        # the axis) gets no conjugate mirrored across it.
        beyond = {
            h.province for h in halves
            if not h.conjugate and np.arctan2(h.centre[1], h.centre[0]) > 1.2
        }
        past += len(beyond)
        assert not any(h.conjugate and h.province in beyond for h in halves)
        # No wall across the seam.
        step = np.abs(lifted[src] - lifted[mesh.nbr])[across_seam] / mesh.length_m[across_seam]
        assert step.max() <= steepest_floor()
        # The lift rises from the other side (seam or axis) over a few node spacings, so
        # no mesh gets a wall: nowhere more than the largest lift times the distance from
        # the other side over two spacings.
        for s in (1.0, -1.0):
            here, there = water & (sign == s) & (lift > 0), water & (sign == -s)
            apart = KDTree(mesh.xyz[there]).query(mesh.xyz[here])[0] * RADIUS
            assert np.all(lift[here] <= lift.max() * np.minimum(1.0, apart / (2 * spacing)))
        beside += int(np.sum((lift > 500) & (from_seam < 4 * spacing)))
    # Plateaus did reach the seam, and provinces stood past it.
    assert beside > 10 and past >= 3


def test_a_conjugate_is_mirrored_where_its_flow_line_crosses_an_oblique_axis() -> None:
    mesh, land, coast, frame, depth = drawn_world("oblique")
    spacing = float(np.sqrt(mesh.area_m2.mean()))
    tolerance = 1.5 * (max(PLATEAU_WALK_STEP_M, spacing) + spacing)
    conjugates = 0
    for sea_seed in range(SEA_SEED, SEA_SEED + 4):
        _, halves = ocean_plateaus(
            mesh, ~land, depth, frame, coast, np.ones(mesh.size), sea_seed
        )
        first = {h.province: h for h in halves if not h.conjugate}
        for half in halves:
            if not half.conjugate:
                continue
            conjugates += 1
            other = first[half.province]
            # On the same small circle about the pole (a parallel), across the axis.
            assert abs(half.centre[2] - other.centre[2]) < 1e-9
            assert half.side == -other.side
            # At the mirrored angle: the axis crosses the parallel at lon = lat.
            lat = float(np.arcsin(other.centre[2]))
            start = float(np.arctan2(other.centre[1], other.centre[0]))
            mirrored = 2 * lat - start
            there = float(np.arctan2(half.centre[1], half.centre[0]))
            turn = (there - mirrored + np.pi) % (2 * np.pi) - np.pi
            assert abs(turn) * RADIUS * np.cos(lat) < tolerance
    # The distance to the axis is half the way along the flow here, so a mirror turned by
    # twice that distance would stop on the axis: these conjugates come from the walk.
    assert conjugates >= 3
