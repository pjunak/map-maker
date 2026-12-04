# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Hotspot tracks on the sea floor: ridges, chains, swells, moats and head plateaus."""

from functools import cache

import numpy as np
import pytest
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_fabric import RidgeFrame, edifice_heights
from map_maker.terrain.pipeline.planet_sea_tracks import (
    CAP_M,
    HEAD_COAST_M,
    HEAD_SHARE,
    MOAT_LOAD,
    MOAT_SHARE,
    ON_RIDGE_MYR,
    RIDGE_RELIEF_M,
    TRACK_COAST_M,
    TRACK_STEP_M,
    TRACK_YOUNGER_MYR,
    YOUNG_FLOOR_MYR,
    HotspotTrack,
    hotspot_tracks,
)
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, plate_tectonics
from map_maker.terrain.pipeline.planet_volcanism import HOTSPOT, place_volcanoes

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type World = tuple[SphereMesh, B, F64, RidgeFrame, F64, Tectonics]

SEA_SEED = 4
RADIUS = 6.0e6
HALF_RATE = 0.08  # m/yr, each plate's speed at the equator
EDGE_LON = 1.6  # where the eastern plate meets a third one moving with it


@cache
def world(nodes: int = 40_000, spread: float = HALF_RATE) -> World:
    """An ocean spreading from a ridge on the meridian 0 about the polar axis (flow lines
    are parallels): plate 0 east of it moves east at HALF_RATE at the equator, plate 1
    west of it west, and plate 2 past EDGE_LON with plate 0. Land over both poles and
    about the meridian 180. The floor ages by ``spread`` (``HALF_RATE``: with its plate);
    a faster spread makes floor younger than a track carried over it. Two tectonic
    plumes, one at the ridge and one on old floor, both on plate 0."""
    mesh = build_mesh(nodes, RADIUS, 6)
    lon = np.arctan2(mesh.xyz[:, 1], mesh.xyz[:, 0])
    lat = np.arcsin(np.clip(mesh.xyz[:, 2], -1, 1))
    land = (np.abs(lat) > 1.2) | (np.cos(lon) < -0.8)
    across = RADIUS * lon
    zeros = np.zeros(mesh.size)
    age = np.minimum(np.abs(across) / spread / 1e6, 200.0)
    frame = RidgeFrame(
        age, across, zeros, np.full(mesh.size, 2 * spread), zeros, zeros, zeros,
        np.zeros(mesh.size, dtype=np.bool_), zeros, np.tile([0.0, 0.0, 1.0], (mesh.size, 1)),
    )
    depth = np.where(land, 0.0, sea_floor.plate_floor_depth_m(age))
    plate = np.where(lon < 0, 1, np.where(lon >= EDGE_LON, 2, 0)).astype(np.int64)
    spin = HALF_RATE / RADIUS
    rotation = np.array([[0.0, 0.0, spin], [0.0, 0.0, -spin], [0.0, 0.0, spin]])
    plume_lon, plume_lat = np.array([0.02, 0.9]), np.array([0.3, -0.4])
    plumes = np.c_[
        np.cos(plume_lat) * np.cos(plume_lon), np.cos(plume_lat) * np.sin(plume_lon),
        np.sin(plume_lat),
    ]
    heading = np.c_[-np.sin(plume_lon), np.cos(plume_lon), np.zeros(2)]
    plates = Tectonics(
        plate, zeros, zeros, zeros, zeros, zeros, zeros, zeros, plumes, heading,
        HALF_RATE * np.cos(plume_lat), rotation, plate, zeros,
    )
    return mesh, land, coast_distance(mesh, land), frame, depth, plates


def tracks(
    nodes: int = 40_000, sea_seed: int = SEA_SEED, kept: float = 1.0,
    spread: float = HALF_RATE, ridge: bool = True,
) -> tuple[F64, tuple[HotspotTrack, ...], dict[str, int]]:
    mesh, land, coast, frame, depth, plates = world(nodes, spread)
    return hotspot_tracks(
        mesh, ~land, depth, frame if ridge else None, coast, plates, np.full(mesh.size, kept),
        sea_seed,
    )


def test_a_sea_plumes_track_rides_its_plate_and_ends_before_land_and_younger_floor() -> None:
    ended = {"by a test": 0, "by its life": 0}
    for spread in (HALF_RATE, 1.5 * HALF_RATE):
        mesh, land, coast, frame, _, plates = world(spread=spread)
        tree = KDTree(mesh.xyz)
        _, found, _ = tracks(spread=spread)
        sea = [t for t in found if t.kind != "tectonic"]
        assert len(sea) >= 6
        for track in sea:
            points, age = track.points, track.age_myr
            # On the small circle about its plate's pole (a parallel), carried with the
            # plate: east on plates 0 and 2, west on plate 1; its age rises from the plume.
            assert np.ptp(points[:, 2]) < 1e-9
            j = np.asarray(tree.query(points)[1], dtype=np.int64)
            lon = np.unwrap(np.arctan2(points[:, 1], points[:, 0]))
            way = 1.0 if plates.plate[j[0]] != 1 else -1.0
            assert np.all(way * np.diff(lon) > 0)
            assert age[0] == 0 and np.all(np.diff(age) > 0)
            # Every sample is at sea, off the shelf strip, on the plume's plate and on
            # floor no younger than itself.
            assert np.all(~land[j] & (coast[j] > TRACK_COAST_M))
            assert np.all(plates.plate[j] == plates.plate[j[0]])
            assert np.all(frame.age_myr[j] >= age - TRACK_YOUNGER_MYR)
            # An on-ridge plume starts on floor under 5 Myr, an off-ridge one on older.
            assert (frame.age_myr[j[0]] < ON_RIDGE_MYR) == (track.kind == "on-ridge")
            # The next sample would fail a test, or the plume's life ran out.
            turn = way * TRACK_STEP_M / (RADIUS * np.sqrt(1 - points[-1, 2] ** 2))
            c, s = np.cos(turn), np.sin(turn)
            x, y, z = points[-1]
            nxt = int(tree.query([c * x - s * y, s * x + c * y, z])[1])
            fails = (
                land[nxt] or coast[nxt] <= TRACK_COAST_M
                or plates.plate[nxt] != plates.plate[j[0]]
                or frame.age_myr[nxt] < age[-1] + (age[1] - age[0]) - TRACK_YOUNGER_MYR
            )
            ended["by a test" if fails else "by its life"] += 1
    assert ended["by a test"] >= 6


def line_change(mesh: SphereMesh, change: F64, track: HotspotTrack) -> F64:
    """The floor's change (m, up) at the node nearest each of the track's samples."""
    return change[KDTree(mesh.xyz).query(track.points)[1]]


def test_young_floor_gets_a_continuous_ridge_and_old_floor_a_lower_ridge_with_edifices() -> None:
    nodes = 160_000
    mesh, _, _, frame, depth, _ = world(nodes)
    tree = KDTree(mesh.xyz)
    young_lines, old_lines, edifices, old_length = [], [], 0, 0.0
    for sea_seed in range(SEA_SEED, SEA_SEED + 3):
        lifted, found, _ = tracks(nodes, sea_seed)
        change = depth - lifted
        for track in found:
            if track.kind == "tectonic":
                continue
            j = tree.query(track.points)[1]
            built_on = frame.age_myr[j] - track.age_myr
            # The ridge: the change at the line less the track's own edifices, away from
            # the swell.
            stands = edifice_heights(mesh, tree, track.edifices, track.edifice_m)
            along = line_change(mesh, change - stands, track)
            away = track.age_myr > 40
            if np.all(built_on < YOUNG_FLOOR_MYR[0]):
                # Built on young floor: a continuous ridge, and no edifices.
                assert len(track.edifices) == 0
                assert np.all(along > 0)
                young_lines.append(along[away])
            elif np.all(built_on > YOUNG_FLOOR_MYR[1]):
                edifices += len(track.edifices)
                old_length += track.length_m
                old_lines.append(along[away])
    young, old = np.concatenate(young_lines), np.concatenate(old_lines)
    assert len(young) > 50 and len(old) > 50
    # On old floor a chain: edifices along it and a lower ridge between them.
    assert edifices / (old_length / 1e6) > 5
    assert np.median(old) < 0.6 * np.median(young)


def test_a_tectonic_plumes_track_carries_a_ridge_and_the_volcanism_stages_chain() -> None:
    # A chain on old floor is about as narrow as Earth's (48-60 km at half relief), so the
    # mesh must be finer than that for every sample's nearest node to stand on it: on 40k
    # nodes (106 km apart) a few fall in the moat beside it.
    nodes = 160_000
    mesh, land, coast, _, depth, plates = world(nodes)
    lifted, found, _ = tracks(nodes)
    tectonic = [t for t in found if t.kind == "tectonic"]
    assert len(tectonic) == 2
    volcanoes = place_volcanoes(mesh, land, coast, plates, 7, np.zeros(mesh.size))
    tree = KDTree(mesh.xyz)
    at_sea = 0
    for track in tectonic:
        # No sea-floor edifices: the volcanism stage stands this chain.
        assert track.major and len(track.edifices) == 0
        assert np.all(line_change(mesh, depth - lifted, track) > 0)
        # The chain's volcanoes at sea, as far as the track runs, stand on the ridge.
        own = (volcanoes.setting == HOTSPOT) & (volcanoes.age_myr <= track.age_myr[-1])
        apart, nearest = KDTree(track.points).query(volcanoes.xyz[own])
        sea = ~land[tree.query(volcanoes.xyz[own])[1]]
        mine = sea & (nearest < len(track.points) - 1)
        mine &= apart * RADIUS < 300e3  # this plume's chain, not the other's
        at_sea += int(mine.sum())
        assert np.all(apart[mine] * RADIUS < track.half_width_m)
    assert at_sea >= 10


def test_tracks_make_no_land_and_nothing_shallower_than_the_cap_and_deepen_by_a_moat() -> None:
    mesh, land, coast, frame, depth, plates = world()
    water = ~land
    lifted, found, _ = tracks()
    assert len(found) >= 8
    assert np.array_equal(lifted[land], depth[land])
    lift = depth - lifted
    up = water & (lift > 0)
    assert up.sum() > 1000
    # Lifted floor stays CAP_M deep unless it was shallower already, and is never deepened
    # by the cap; the area shallower than 200 m does not grow.
    assert np.all((lifted[up] >= CAP_M - 1e-6) | (lifted[up] == depth[up]))
    assert np.all(water[lifted < 200] <= (depth[lifted < 200] < 200))
    # The only deepening is a moat: a share of the load's relief at most.
    most = MOAT_SHARE * MOAT_LOAD * RIDGE_RELIEF_M[1] * 1.25
    assert 0 < -lift.min() <= most
    # A floor already near the cap is lifted no shallower than it.
    shallow = np.where(water, np.minimum(depth, 900.0), 0.0)
    near, _, _ = hotspot_tracks(
        mesh, water, shallow, frame, coast, plates, np.ones(mesh.size), SEA_SEED
    )
    assert np.all(near[water] >= np.minimum(shallow[water], CAP_M) - 1e-6)
    # An authored area that keeps no structure gets none, half of it half.
    flat, _, _ = tracks(kept=0.0)
    assert np.array_equal(flat, depth)
    # Without a ridge frame the floor counts as old: no on-ridge plume, no head plateau.
    _, bare, refused = tracks(ridge=False)
    assert bare and all(t.kind != "on-ridge" and t.head is None for t in bare)
    assert refused.get("no ridge frame", 0) > 0


def test_on_the_finished_floor_tracks_make_nothing_shallower_than_their_cap(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A small planet with a polar continent, its whole floor built with and without the
    # tracks: they are the floor's last step, so what they lift is their own lift.
    mesh = build_mesh(40_000, RADIUS, 6)
    land = mesh.xyz[:, 2] > 0.6
    water = ~land
    coast = coast_distance(mesh, land)
    plates = plate_tectonics(mesh, land, coast, 3)
    final = -sea_floor.ocean_floor(mesh, coast, water, 3, SEA_SEED, None, plates)
    seen: list[tuple[HotspotTrack, ...]] = []

    def without(
        mesh: SphereMesh, water: B, depth: F64, frame: RidgeFrame | None, coast_m: F64,
        plates: Tectonics, kept: F64, sea_seed: int,
    ) -> tuple[F64, tuple[HotspotTrack, ...], dict[str, int]]:
        seen.append(hotspot_tracks(mesh, water, depth, frame, coast_m, plates, kept, sea_seed)[1])
        return depth, (), {}

    monkeypatch.setattr(sea_floor, "hotspot_tracks", without)
    bare = -sea_floor.ocean_floor(mesh, coast, water, 3, SEA_SEED, None, plates)
    assert len(seen[0]) >= 3
    up = water & (final < bare)
    assert up.sum() > 1000
    assert np.all(final[up] >= CAP_M - 1e-6)
    assert not np.any(water & (bare >= 200) & (final < 200))
    assert np.array_equal(final[land], bare[land])


def test_the_same_seed_draws_the_same_tracks_and_two_meshes_share_all_but_a_few() -> None:
    lifted, found, refused = tracks()
    again, same, refused_again = tracks()
    assert np.array_equal(again, lifted) and refused_again == refused
    assert [(t.kind, t.plume, t.points.tolist()) for t in same] == [
        (t.kind, t.plume, t.points.tolist()) for t in found
    ]
    other, others, _ = tracks(sea_seed=SEA_SEED + 1)
    assert not np.array_equal(other, lifted)
    sea = {t.plume for t in found if t.kind != "tectonic"}
    assert sea != {t.plume for t in others if t.kind != "tectonic"}
    # On a finer mesh the same plumes are drawn but for draws at a gate's edge, and a
    # shared track runs the same line, its end within a few samples.
    _, fine, _ = tracks(90_000)
    coarse_by = {(t.kind, t.plume): t for t in found}
    fine_by = {(t.kind, t.plume): t for t in fine}
    shared = coarse_by.keys() & fine_by.keys()
    assert len(shared) >= max(len(coarse_by), len(fine_by)) - 2
    for key in shared:
        a, b = coarse_by[key].points, fine_by[key].points
        n = min(len(a), len(b))
        assert np.array_equal(a[:n], b[:n])
        assert abs(len(a) - len(b)) <= max(0.1 * n, 15)


def test_a_head_plateau_stands_at_the_old_end_of_about_the_stated_share_of_tracks() -> None:
    mesh, land, coast, _, depth, _ = world()
    tree = KDTree(mesh.xyz)
    ends = heads = 0
    for sea_seed in range(SEA_SEED, SEA_SEED + 8):
        lifted, found, _ = tracks(sea_seed=sea_seed)
        lift = depth - lifted
        for track in found:
            end = int(tree.query(track.points[-1])[1])
            if coast[end] <= HEAD_COAST_M:
                assert track.head is None
                continue
            ends += 1
            if track.head is None:
                continue
            heads += 1
            # The head stands at the track's old end, and lifts the floor about it.
            assert np.array_equal(track.head, track.points[-1])
            assert len(track.head_nodes) > 3 and not land[track.head_nodes].any()
            near = np.asarray(tree.query_ball_point(track.head, 400e3 / RADIUS))
            assert lift[near].max() > 1000
    share = heads / ends
    assert ends > 60 and abs(share - HEAD_SHARE) < 0.15, (heads, ends)
