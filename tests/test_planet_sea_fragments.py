# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Continental fragments on the sea floor: slivers rifted off passive coasts."""

from functools import cache

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_fabric import RidgeFrame, ridge_frame
from map_maker.terrain.pipeline.planet_sea_fragments import (
    FRAGMENT_AXIS_M,
    FRAGMENT_COAST_AGE_MYR,
    FRAGMENT_FADE_M,
    FRAGMENT_FAR_M,
    FRAGMENT_PARENT_M2,
    FRAGMENT_PASSIVE,
    FRAGMENT_PER_M2,
    FRAGMENT_SHALLOWEST_M,
    Fragment,
    continental_fragments,
)
from map_maker.terrain.pipeline.planet_sea_margins import land_part_area
from map_maker.terrain.pipeline.planet_tectonics import plate_tectonics

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type World = tuple[SphereMesh, B, F64, RidgeFrame, F64, F64, F64]

SEED, SEA_SEED = 3, 4
RADIUS = 6.0e6
SEEDS = range(SEA_SEED, SEA_SEED + 6)
# Earth's submerged continental parts: 4.23 M km2 of its 260 M km2 of far sea.
EARTH_SHARE = 0.0163


@cache
def world(nodes: int = 40_000) -> World:
    """An ocean spreading from a ridge along the meridian 0 about the polar axis (flow
    lines are parallels, isochrons meridians), at 0.08 m/yr each side; a continent over
    both poles and about the meridian 180, passive on its western shore (east of the ridge)
    and active on its eastern one, and an island of about 280,000 km2 east of the ridge.
    Returns the mesh, land, coast distance, ridge frame, floor, margin kind and land part
    area."""
    mesh = build_mesh(nodes, RADIUS, 6)
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    lat = np.arcsin(np.clip(mesh.xyz[:, 2], -1, 1))
    island = np.hypot(lon - 1.3, lat) < 0.05
    land = (np.abs(lat) > 1.2) | (np.cos(lon) < -0.8) | island
    coast = coast_distance(mesh, land)
    pole = np.tile([0.0, 0.0, 1.0], (mesh.size, 1))
    signed = RADIUS * np.cos(lat) * lon
    frame = ridge_frame(
        mesh.xyz, RADIUS, pole, np.zeros(mesh.size), signed, np.full(mesh.size, 0.16), 0.08,
        SEED,
    )
    depth = np.where(land, 0.0, sea_floor.plate_floor_depth_m(frame.age_myr))
    kind = np.where(lon > 0, 0.0, 1.0)
    return mesh, land, coast, frame, depth, kind, land_part_area(mesh, land)


def fragments(
    nodes: int = 40_000, sea_seed: int = SEA_SEED, kept: float = 1.0, ridge: bool = True,
    depth: F64 | None = None,
) -> tuple[F64, tuple[Fragment, ...], dict[str, int]]:
    mesh, land, coast, frame, floor, kind, part = world(nodes)
    return continental_fragments(
        mesh, ~land, floor if depth is None else depth, frame if ridge else None, coast, kind,
        part, np.full(mesh.size, kept), sea_seed,
    )


def nearest(mesh: SphereMesh, points: F64) -> NDArray[np.int64]:
    return np.asarray(KDTree(mesh.xyz).query(points)[1], dtype=np.int64)


def test_a_fragment_lies_off_a_passive_coast_of_a_large_land_on_its_flank_short_of_the_axis() -> (
    None
):
    mesh, land, coast, frame, _, kind, part = world()
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    found = 0
    for sea_seed in SEEDS:
        for f in fragments(sea_seed=sea_seed)[1]:
            found += 1
            c, j = nearest(mesh, np.stack([f.coast, f.centre]))
            # The coast: at sea beside the large continent (not the island), passive, on
            # floor older than the stated age.
            beside = mesh.nbr[src == c]
            assert not land[c] and part[beside].max() > FRAGMENT_PARENT_M2
            assert kind[c] < FRAGMENT_PASSIVE and frame.age_myr[c] > FRAGMENT_COAST_AGE_MYR
            # The centre: at sea, off any land by half the short axis and the fade's far
            # end, on the coast's flank, on younger floor, short of the axis by half the
            # short axis and the stated gap; it covers no land.
            half_short = np.sqrt(f.area_m2 / np.pi / f.aspect)
            assert coast[j] >= half_short + FRAGMENT_FADE_M[1]
            assert not land[j] and frame.across_m[j] * frame.across_m[c] > 0 and lon[j] > 0
            assert frame.age_myr[j] < frame.age_myr[c]
            assert abs(frame.across_m[j]) > half_short + FRAGMENT_AXIS_M
            assert not land[f.nodes].any() and np.all(frame.across_m[f.nodes] > 0)
    assert found >= 30


def test_fragments_make_no_land_never_deepen_and_lift_no_floor_past_their_shallowest() -> None:
    mesh, land, _, _, depth, _, _ = world()
    lifted, found, _ = fragments()
    assert len(found) >= 5
    assert np.array_equal(lifted[land], depth[land])
    assert np.all(lifted <= depth)
    lift = depth - lifted
    assert (lift > 100).sum() > 300
    # Only a fragment's nodes move, and none is lifted shallower than the stated depth.
    on = np.zeros(mesh.size, dtype=bool)
    for f in found:
        on[f.nodes] = True
    assert np.all(lift[~on] == 0)
    assert np.all(lifted[lift > 0] >= FRAGMENT_SHALLOWEST_M - 1e-6)
    # Floor already that shallow is left as it is.
    shallow = np.where(land, 0.0, np.minimum(depth, FRAGMENT_SHALLOWEST_M))
    same, _, _ = fragments(depth=shallow)
    assert np.array_equal(same, shallow)


def test_on_the_finished_floor_fragments_make_nothing_shallower_than_200_m(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A small planet with a polar continent, its whole floor built with and without them.
    mesh = build_mesh(40_000, RADIUS, 6)
    land = mesh.xyz[:, 2] > 0.6
    water = ~land
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 3)
    final = -sea_floor.ocean_floor(mesh, coast, water, 3, SEA_SEED, None, plates)
    seen: list[tuple[Fragment, ...]] = []

    def without(
        mesh: SphereMesh, water: B, depth: F64, frame: RidgeFrame | None, coast_m: F64,
        kind: F64, part_m2: F64, kept: F64, sea_seed: int,
    ) -> tuple[F64, tuple[Fragment, ...], dict[str, int]]:
        seen.append(continental_fragments(
            mesh, water, depth, frame, coast_m, kind, part_m2, kept, sea_seed
        )[1])
        return depth, (), {}

    monkeypatch.setattr(sea_floor, "continental_fragments", without)
    bare = -sea_floor.ocean_floor(mesh, coast, water, 3, SEA_SEED, None, plates)
    assert len(seen[0]) >= 1
    assert (water & (final < bare - 100)).sum() > 100
    assert not np.any(water & (bare >= 200) & (final < 200))
    assert np.array_equal(final[land], bare[land])


def test_a_fragment_is_long_along_the_isochron_with_its_own_top_of_banks_and_troughs() -> None:
    mesh, land, _, _, depth, _, _ = world()
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    lat = np.arcsin(np.clip(mesh.xyz[:, 2], -1, 1))
    # A rough floor: 300 m rms of white noise on every sea node.
    noise = 300.0 * np.random.default_rng(0).standard_normal(mesh.size)
    rough = np.where(land, 0.0, depth + noise)
    ratios, kept_noise, spreads = [], [], []
    for sea_seed in SEEDS:
        lifted, found, _ = fragments(sea_seed=sea_seed, depth=rough)
        smooth, _, _ = fragments(sea_seed=sea_seed)
        cover = np.zeros(mesh.size)
        for f in found:
            cover[f.nodes] = np.maximum(cover[f.nodes], f.weight)
        for f in found:
            on = f.nodes[f.weight > 0.5]
            if len(on) < 8:
                continue
            # Isochrons are meridians here: the spread along them against along the flow.
            c = int(nearest(mesh, f.centre[None])[0])
            along = lat[on] - lat[c]
            across = np.cos(lat[c]) * np.angle(np.exp(1j * (lon[on] - lon[c])))
            ratios.append(float(np.std(along) / np.std(across)))
            core = f.nodes[f.weight >= 0.95]
            if len(core) >= 8:
                spreads.append(float(np.std(smooth[core])))
        # Under a full weight the fabric is replaced by the fragment's own top: what is
        # left of the rough floor's noise there, against the noise.
        core = cover >= 0.95
        kept_noise.append(float(np.std((lifted - smooth)[core]) / np.std(noise[core])))
    assert len(ratios) >= 20
    assert np.median(ratios) > 1.3 and np.mean(np.asarray(ratios) > 1) >= 0.8
    # Measured: at most 0.03 of the noise stays on a seed's core. The top is no level floor
    # but banks and troughs: a median spread of 247 m over 40 cores. (Its relief has 80 km
    # features, finer than this mesh's 106 km, so the roughness between neighbouring nodes
    # is compared with the floor's beside it on the measured world, not here.)
    assert max(kept_noise) < 0.2
    assert len(spreads) >= 20 and np.median(spreads) > 150


def test_the_same_seed_draws_the_same_fragments_and_two_meshes_share_all_but_a_few() -> None:
    lifted, found, refused = fragments()
    again, same, refused_again = fragments()
    assert np.array_equal(again, lifted) and refused_again == refused

    def drawn(fs: tuple[Fragment, ...]) -> list[tuple[float, float, float]]:
        return [(f.gap_m, f.top_m, f.aspect) for f in fs]

    assert drawn(same) == drawn(found)
    other, others, _ = fragments(sea_seed=SEA_SEED + 1)
    assert not np.array_equal(other, lifted) and drawn(others) != drawn(found)
    # On a finer mesh the same fragments are drawn but for draws at a gate's edge, and a
    # shared one stands where it stood. Measured over these six seeds: 78 of 101 shared
    # (13 of 17 on the first), up to 206 km apart. Of the 23 that differ, the first
    # differing draw of 10 put the centre at the edge of the stand-off from land (the coast
    # distance read at the nearest node), of 5 met the coast's reach at its edge (the
    # coastline read between a coast node and its land neighbours) and of 8 the faded edge
    # of an earlier fragment, most of them after an earlier one stood elsewhere. A 90k mesh
    # shares 81 of 101 with the fine one: these edges are read to a node's spacing.
    total = shared = 0
    for sea_seed in SEEDS:
        coarse = fragments(sea_seed=sea_seed)[1]
        fine = fragments(160_000, sea_seed=sea_seed)[1]
        pairs = [
            (a, b) for a, b in zip(coarse, fine, strict=False) if drawn((a,)) == drawn((b,))
        ]
        total += max(len(coarse), len(fine))
        shared += len(pairs)
        for a, b in pairs:
            assert np.arccos(np.clip(a.centre @ b.centre, -1, 1)) * RADIUS < 250e3
    assert shared >= 0.75 * total
    # A sea area that keeps no structure gets none; with no ridge frame there are none.
    depth = world()[4]
    flat, _, _ = fragments(kept=0.0)
    assert np.array_equal(flat, depth)
    half, _, _ = fragments(kept=0.5)
    assert np.allclose(depth - half, 0.5 * (depth - lifted))
    bare, none, _ = fragments(ridge=False)
    assert none == () and np.array_equal(bare, depth)


def test_their_count_and_area_follow_earths_share_of_the_far_sea() -> None:
    mesh, land, coast, _, _, _, _ = world()
    far = ~land & (coast >= FRAGMENT_FAR_M)
    far_m2 = float(mesh.area_m2[far].sum())
    expected = FRAGMENT_PER_M2 * far_m2
    shares = []
    for sea_seed in range(SEA_SEED, SEA_SEED + 10):
        _, found, _ = fragments(sea_seed=sea_seed)
        assert len(found) in (int(expected), int(expected) + 1)
        cover = np.zeros(mesh.size)
        for f in found:
            cover[f.nodes] = np.maximum(cover[f.nodes], f.weight)
        shares.append(float(mesh.area_m2[far & (cover > 0.5)].sum()) / far_m2)
    # The areas are fitted so that, on a drawn world, the area with weight over 0.5 is
    # Earth's share of the far sea past the shelf edge (a median of 1.64 % over 21 seeds,
    # 1.25 to 1.92 %), where part of it lies within 200 km past the shelf edge. This world
    # has no shelf, so all of it counts: a median of 1.91 % (1.60 to 2.08 % by seed).
    assert 1.0 < np.median(shares) / EARTH_SHARE < 2.0, shares
