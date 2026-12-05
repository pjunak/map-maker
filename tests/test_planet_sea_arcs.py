# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Island arcs on the sea floor: frontal arcs behind ocean trenches, remnant arcs past
back-arc basins."""

from dataclasses import replace
from functools import cache

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_arcs import (
    ARC_BEHIND_M,
    ARC_SHALLOWEST_M,
    REMNANT_PAST_BASIN_M,
    island_arcs,
)
from map_maker.terrain.pipeline.planet_sea_features import back_arc_weight, ocean_trench_gate
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, plate_tectonics

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type World = tuple[SphereMesh, B, F64, Tectonics, F64]

SEED, SEA_SEED = 3, 4
# A small planet, so that a 40,000-node mesh (35 km between nodes) resolves the ridges.
RADIUS = 2.0e6
DEPTH_M = 5000.0


@cache
def world(nodes: int = 40_000) -> World:
    """A plate boundary along the great circle y = 0, the down-going plate on y > 0 (its
    foreland side); it closes at 0.1 m/yr times z, so north of the equator and fully past
    z = 0.5, and opens south of it. A continent over the far side (x < -0.6) and a flat
    floor DEPTH_M deep. Returns the mesh, land, coast distance, plates and where the trench
    stands (its gate's presence)."""
    mesh = build_mesh(nodes, RADIUS, 6)
    x, y, z = mesh.xyz.T
    land = x < -0.6
    coast = coast_distance(mesh, land)
    n = mesh.size
    zero = np.zeros(n)
    across = RADIUS * np.arcsin(np.clip(y, -1, 1))
    plates = Tectonics(
        plate=np.zeros(n, np.int64), velocity_east=zero, velocity_north=zero,
        boundary_m=np.abs(across), across_m=across, convergence=0.1 * z,
        belt_convergence=0.1 * z, leading=zero, plumes=np.zeros((0, 3)),
        plume_heading=np.zeros((0, 3)), plume_speed_m_yr=np.zeros(0),
        rotation=np.zeros((1, 3)), across_plate=np.zeros(n, np.int64), side=np.ones(n),
    )
    return mesh, land, coast, plates, ocean_trench_gate(mesh, plates, coast, SEED)[0]


def arcs(
    nodes: int = 40_000, sea_seed: int = SEA_SEED, kept: float = 1.0, depth: F64 | None = None
) -> tuple[F64, F64, F64]:
    mesh, land, coast, plates, gate = world(nodes)
    floor = np.where(land, 0.0, DEPTH_M) if depth is None else depth
    return island_arcs(
        mesh, ~land, floor, coast, plates, gate, np.full(mesh.size, kept), sea_seed
    )


def test_a_frontal_arc_stands_behind_its_trench_and_only_where_the_trench_does() -> None:
    mesh, land, coast, plates, gate = world()
    behind = -plates.across_m
    _, frontal, _ = arcs()
    crest = frontal > 0.5
    assert crest.sum() > 50
    # Its crest stands on the overriding side about ARC_BEHIND_M behind the boundary
    # (measured: 21 to 185 km, median 111 km, over 197 nodes).
    assert np.all(np.abs(behind[crest] - ARC_BEHIND_M) < 100e3)
    assert abs(np.median(behind[crest]) - ARC_BEHIND_M) < 15e3
    # Only where the trench is gated: on closing boundaries (z > 0) away from land.
    assert np.all(gate[crest] > 0) and np.all(mesh.xyz[crest, 2] > 0)
    assert np.all(frontal[plates.convergence <= 0.01] == 0)
    assert np.all(frontal[coast < 150e3] == 0) and np.all(frontal[land] == 0)
    # Past the trench axis (40 km on the down-going side) only the end of its flank is
    # left (measured: a weight of at most 0.116 there, 0.45 at the boundary, where the
    # crest stands nearest; the weight is the trench's presence, not its strength).
    assert frontal[behind < -40e3].max() < 0.15


def test_a_remnant_arc_stands_past_a_back_arc_basins_far_edge_and_nowhere_without_one() -> (
    None
):
    mesh, land, coast, plates, _ = world()
    behind = -plates.across_m
    basin, far = back_arc_weight(mesh, ~land, coast, plates, SEA_SEED)
    _, frontal, remnant = arcs()
    crest = remnant > 0.5
    assert crest.sum() > 50
    # Measured: 130 nodes, 30 km nearer to 27 km farther than the stated crest.
    assert np.all(np.abs(behind[crest] - far[crest] - REMNANT_PAST_BASIN_M) < 50e3)
    # It stands beside a basin: within 250 km of a node of a basin's core.
    unit = mesh.xyz
    core = basin > 0.5
    apart = KDTree(unit[core]).query(unit[remnant > 0])[0] * RADIUS
    assert apart.max() < 250e3 * 1.01
    # Where the boundary opens there is no basin and no remnant arc; the two arcs are apart.
    assert np.all(remnant[plates.convergence <= 0.01] == 0)
    assert not np.any((frontal > 0.01) & (remnant > 0.01))
    # Where the nearest boundary changes (``side`` 0) the distance behind it jumps: the
    # remnant arc fades out there, as the basin does.
    changes = replace(plates, side=np.where(mesh.xyz[:, 0] > 0, 0.0, 1.0))
    _, _, cut = island_arcs(
        mesh, ~land, np.where(land, 0.0, DEPTH_M), coast, changes, world()[4],
        np.ones(mesh.size), SEA_SEED,
    )
    assert (cut > 0.5).any() and np.all(cut[mesh.xyz[:, 0] > 0] == 0)


def test_arcs_make_no_land_never_deepen_and_lift_nothing_above_their_shallowest() -> None:
    land = world()[1]
    depth = np.where(land, 0.0, DEPTH_M)
    lifted, frontal, remnant = arcs()
    assert np.array_equal(lifted[land], depth[land])
    assert np.all(lifted <= depth)
    lift = depth - lifted
    # Measured: 506 nodes lifted by over 1 km, the shallowest left 419 m deep.
    assert (lift > 1000).sum() > 100
    assert np.all(lift[(frontal == 0) & (remnant == 0)] == 0)
    assert np.all(lifted[lift > 0] >= ARC_SHALLOWEST_M - 1e-6)
    # Floor already that shallow is left as it is.
    shallow = np.where(land, 0.0, ARC_SHALLOWEST_M)
    assert np.array_equal(arcs(depth=shallow)[0], shallow)


def test_on_the_finished_floor_arcs_make_nothing_shallower_than_200_m(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A small planet with a polar continent, its whole floor built with and without them.
    mesh = build_mesh(40_000, 6.0e6, 6)
    land = mesh.xyz[:, 2] > 0.6
    water = ~land
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 3)
    final = -sea_floor.ocean_floor(mesh, coast, water, 3, SEA_SEED, None, plates)

    def without(
        mesh: SphereMesh, water: B, depth: F64, coast_m: F64, plates: Tectonics, gate: F64,
        kept: F64, sea_seed: int,
    ) -> tuple[F64, F64, F64]:
        return depth, np.zeros(mesh.size), np.zeros(mesh.size)

    monkeypatch.setattr(sea_floor, "island_arcs", without)
    bare = -sea_floor.ocean_floor(mesh, coast, water, 3, SEA_SEED, None, plates)
    assert (water & (final < bare - 100)).sum() > 20
    assert not np.any(water & (final > bare + 1e-6))
    assert not np.any(water & (bare >= 200) & (final < 200))
    assert np.array_equal(final[land], bare[land])


def test_arcs_are_fields_of_the_seed_alike_on_two_meshes_and_scaled_by_kept() -> None:
    lifted, frontal, remnant = arcs()
    again = arcs()
    assert all(np.array_equal(a, b) for a, b in zip(again, (lifted, frontal, remnant), strict=True))
    # Another sea seed: other tops, lumps and crest lines on the same boundaries (measured:
    # 54 % of the crest nodes of either seed shared, 1,488 nodes lifted otherwise).
    mesh, land, _, _, gate = world()
    other, o_frontal, _ = arcs(sea_seed=SEA_SEED + 1)
    assert (np.abs(other - lifted)[~land] > 10).sum() > 500
    a, b = o_frontal > 0.5, frontal > 0.5
    assert np.all(gate[a] > 0) and (a & b).sum() > 0.3 * (a | b).sum()
    # A finer mesh (18 km between nodes): the lift at the coarse mesh's nodes against the
    # fine mesh's nearest nodes, up to 9 km away. Measured: p99 184 m; on the frontal
    # arcs p99 630 m and at most 1,209 m, where they lift by up to 4.6 km and their flanks
    # fall by up to 131 m/km over that offset; the worst, 1,696 m, on a remnant arc's end,
    # whose fade reads the distance to the basin's core nodes, placed to a node's spacing.
    fine_mesh, fine_land, _, _, _ = world(160_000)
    fine = arcs(160_000)[0]
    near = KDTree(fine_mesh.xyz).query(mesh.xyz)[1]
    sea = ~land & ~fine_land[near]
    diff = np.abs(lifted - fine[near])[sea]
    assert np.percentile(diff, 99) < 250 and diff.max() < 2000
    assert np.abs(lifted - fine[near])[sea & (frontal > 0.01)].max() < 1500
    # A sea area that keeps no structure gets no arcs; half keeps half the lift.
    depth = np.where(land, 0.0, DEPTH_M)
    assert np.array_equal(arcs(kept=0.0)[0], depth)
    assert np.allclose(depth - arcs(kept=0.5)[0], 0.5 * (depth - lifted))


def test_neighbouring_nodes_on_an_arc_differ_by_less_than_the_ports_bound() -> None:
    mesh, land, _, _, _ = world()
    lifted, frontal, remnant = arcs()
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    on = ((frontal > 0.01) | (remnant > 0.01))[src] & ~land[src] & ~land[mesh.nbr]
    step = np.abs(lifted[src] - lifted[mesh.nbr])[on] / (mesh.length_m[on] / 1e3)
    # Measured: p99 65 m/km, at most 131 m/km (a remnant arc's 30 km half width).
    assert step.max() < 412.0
