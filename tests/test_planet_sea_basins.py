# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Enclosed sea basins drawn shallow one by one (ADR-0189, P3), on synthetic spheres."""

from functools import cache

import numpy as np
import pytest
from numpy.typing import NDArray

from map_maker.terrain.domain.sea_floor import SeaProfile
from map_maker.terrain.pipeline import planet_sea_basins as basins
from map_maker.terrain.pipeline import planet_sea_floor as sea_floor
from map_maker.terrain.pipeline.planet_forcing import coast_distance
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, build_mesh
from map_maker.terrain.pipeline.planet_sea_areas import SeaAreas
from map_maker.terrain.pipeline.planet_sea_margins import PART_SLOPE, SLOPE_RANGE_KM

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

RADIUS = 2.0e6
SEED = 3


def _cap(mesh: SphereMesh, lon: float, lat: float, radius_m: float) -> B:
    lo, la = np.radians(lon), np.radians(lat)
    centre = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)])
    return mesh.xyz @ centre > np.cos(radius_m / RADIUS)


@cache
def world() -> tuple[SphereMesh, B, F64, dict[str, B]]:
    """An ocean over the southern hemisphere and land over the northern one, with three
    round seas 350 km in radius cut into the land: "north" at 50° N, closed; "closed" at
    15° N, closed; and "open" at 15° N, joined to the ocean by a strait 200 km wide."""
    mesh = build_mesh(50_000, RADIUS, 6)
    seas = {
        "north": _cap(mesh, 0.0, 50.0, 350e3),
        "closed": _cap(mesh, 180.0, 15.0, 350e3),
        "open": _cap(mesh, 90.0, 15.0, 350e3),
    }
    lon = np.degrees(mesh.lon)
    lat = np.degrees(mesh.lat)
    across = np.radians(np.abs(lon - 90.0)) * np.cos(mesh.lat) * RADIUS
    strait = (lat >= -1.0) & (lat <= 15.0) & (across < 100e3)
    land = (mesh.xyz[:, 2] > 0) & ~(seas["north"] | seas["closed"] | seas["open"] | strait)
    return mesh, land, coast_distance(mesh, land), seas


def _centre(mesh: SphereMesh, sea: B) -> int:
    """The node of ``sea`` farthest from its edge."""
    nodes = np.flatnonzero(sea)
    middle = mesh.xyz[nodes].mean(axis=0)
    return int(nodes[np.argmax(mesh.xyz[nodes] @ middle)])


def test_enclosed_seas_are_basins_and_the_open_ocean_is_not() -> None:
    mesh, land, coast, seas = world()
    label = basins.enclosed_basins(mesh, ~land, coast)
    assert np.all(label[land] == -1)
    found = {name: int(label[_centre(mesh, sea)]) for name, sea in seas.items()}
    assert min(found.values()) >= 0 and len(set(found.values())) == 3, found
    # Each sea is its own basin, almost whole (the strait's mouth may stay outside).
    for name, sea in seas.items():
        assert np.mean(label[sea] == found[name]) > 0.95, name
    # The open ocean, far from land, is no basin.
    assert label[_centre(mesh, mesh.xyz[:, 2] < -0.9)] == -1


def _drawn(monkeypatch: pytest.MonkeyPatch, low: float, high: float) -> None:
    monkeypatch.setattr(basins, "SHALLOW_CHANCE", (low, high))


def test_a_basin_drawn_shallow_follows_earths_profile_and_one_not_drawn_keeps_its_floor(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mesh, land, coast, seas = world()
    water = ~land
    rng = np.random.default_rng(1)
    depth = np.where(water, 3000.0 + 500.0 * rng.random(mesh.size), 0.0)
    # Below 40° every basin is drawn, from 40° up none.
    _drawn(monkeypatch, 1.0, 0.0)
    new = basins.shallow_basins(mesh, water, coast, depth, SEED)
    label = basins.enclosed_basins(mesh, water, coast)
    profile = np.interp(coast / 1e3, basins.SHALLOW_PROFILE_KM, basins.SHALLOW_PROFILE_M)
    for name in ("closed", "open"):
        inside = label == label[_centre(mesh, seas[name])]
        # Shallow throughout, on Earth's shallow basins' depth by coast distance.
        assert new[inside].max() < 200.0
        assert np.array_equal(new[inside], np.minimum(depth, profile)[inside])
    assert new[_centre(mesh, seas["open"])] == pytest.approx(99.0)
    # The basin not drawn, closed and so beyond any open side, is unchanged node for node,
    # and so is land.
    north = seas["north"]
    assert np.array_equal(new[north], depth[north])
    assert np.array_equal(new[land], depth[land])
    # With no basin drawn the floor is the one given.
    _drawn(monkeypatch, 0.0, 0.0)
    assert basins.shallow_basins(mesh, water, coast, depth, SEED) is depth


def test_the_open_side_falls_to_the_floor_outside_without_a_step(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mesh, land, coast, seas = world()
    water = ~land
    depth = np.where(water, 4000.0, 0.0)
    _drawn(monkeypatch, 1.0, 0.0)
    new = basins.shallow_basins(mesh, water, coast, depth, SEED)
    label = basins.enclosed_basins(mesh, water, coast)
    drawn = np.isin(label, [label[_centre(mesh, seas[name])] for name in ("open", "closed")])
    # Outside the basins only the ocean off the strait changes, rising towards the basin,
    # and only within the open side's length of it.
    outside = water & ~drawn & (new != depth)
    assert outside.sum() > 50
    gap = np.arccos(np.clip(mesh.xyz[outside] @ mesh.xyz[_centre(mesh, seas["open"])], -1, 1))
    assert gap.max() * RADIUS < 350e3 + 200e3 + basins.OPEN_SIDE_M
    assert np.all(new[outside] < depth[outside])
    # No step from a changed node steeper than the steepest slope the sea floor intends:
    # the continental slope at its shortest length, a small island's (6 km), 412 m/km.
    shortest = SLOPE_RANGE_KM[0] * 1e3 * PART_SLOPE
    d = np.linspace(0.0, 3 * shortest, 3001)
    fall = sea_floor.margin_fall(d, shortest) * (sea_floor.SLOPE_FOOT_M - sea_floor.SHELF_EDGE_M)
    steepest = float(np.gradient(fall, d).max())
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    both = water[src] & water[mesh.nbr] & (new[src] != depth[src])
    step = np.abs(new[src] - new[mesh.nbr])[both] / mesh.length_m[both]
    assert step.max() <= steepest, (step.max() * 1e3, steepest * 1e3)


@cache
def joined() -> tuple[SphereMesh, B, F64, B, B]:
    """Land over the northern hemisphere with two round seas 350 km in radius, at 25° N
    and 60° N on one meridian, joined by a strait 100 km wide; an ocean in the south."""
    mesh = build_mesh(50_000, RADIUS, 6)
    south, north = _cap(mesh, 0.0, 25.0, 350e3), _cap(mesh, 0.0, 60.0, 350e3)
    lat = np.degrees(mesh.lat)
    across = np.abs(mesh.lon) * np.cos(mesh.lat) * RADIUS
    strait = (lat >= 25.0) & (lat <= 60.0) & (across < 50e3)
    land = (mesh.xyz[:, 2] > 0) & ~(south | north | strait)
    return mesh, land, coast_distance(mesh, land), south, north


def test_a_basin_not_drawn_beside_a_drawn_one_rises_only_within_the_open_side(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mesh, land, coast, south, north = joined()
    water = ~land
    label = basins.enclosed_basins(mesh, water, coast)
    low, high = label[_centre(mesh, south)], label[_centre(mesh, north)]
    assert low >= 0 and high >= 0 and low != high
    depth = np.where(water, 3000.0 + 500.0 * np.random.default_rng(2).random(mesh.size), 0.0)
    # The basin at 25° N is drawn, the one at 60° N is not.
    _drawn(monkeypatch, 1.0, 0.0)
    new = basins.shallow_basins(mesh, water, coast, depth, SEED)
    assert new[_centre(mesh, south)] < 200.0
    # The basin not drawn takes the drawn one's open side: it changes only to shallower,
    # and only within the open side's length of the drawn basin (a straight line is no
    # longer than the way through water); beyond that it keeps its floor node for node.
    inside = label == high
    changed = inside & (new != depth)
    assert changed.sum() > 10
    assert np.all(new[changed] < depth[changed])
    drawn = mesh.xyz[label == low]
    gap = np.arccos(np.clip(mesh.xyz[inside] @ drawn.T, -1, 1)).min(axis=1) * RADIUS
    beyond = gap >= basins.OPEN_SIDE_M
    assert beyond.sum() > 10
    assert np.array_equal(new[inside][beyond], depth[inside][beyond])
    assert np.array_equal(new[land], depth[land])


def test_the_draw_is_seeded_by_each_basins_place_at_earths_frequency() -> None:
    # Two hundred basins: the mesh cut into the cells of 200 centres.
    mesh = build_mesh(20_000, 6.0e6, 6)
    centres = build_mesh(200, 6.0e6, 9).xyz
    label = np.argmax(mesh.xyz @ centres.T, axis=1).astype(np.int64)
    labels, first = basins.basin_draws(mesh, label, 11)
    again = basins.basin_draws(mesh, label, 11)[1]
    assert np.array_equal(first, again)
    # Neither the basins' order nor their labels change a basin's draw.
    shuffled = np.random.default_rng(0).permutation(len(labels))
    relabelled, second = basins.basin_draws(mesh, shuffled[label] + 7, 11)
    by_node = first[np.searchsorted(labels, label)]
    assert np.array_equal(by_node, second[np.searchsorted(relabelled, shuffled[label] + 7)])
    # Another seed draws others, and over many seeds each basin is drawn at Earth's
    # frequency for its latitude.
    assert not np.array_equal(first, basins.basin_draws(mesh, label, 12)[1])
    count = np.zeros(len(labels))
    seeds = 200
    for seed in range(seeds):
        count += basins.basin_draws(mesh, label, seed)[1]
    weight = mesh.area_m2
    centre = np.stack([np.bincount(label, weight * mesh.xyz[:, k]) for k in range(3)], axis=1)
    high = np.abs(np.degrees(np.arcsin(centre[:, 2] / np.linalg.norm(centre, axis=1)))) >= 40
    low_rate = count[~high].sum() / (seeds * (~high).sum())
    high_rate = count[high].sum() / (seeds * high.sum())
    # Binomial standard errors are under 0.005 for both.
    assert abs(low_rate - basins.SHALLOW_CHANCE[0]) < 0.02, low_rate
    assert abs(high_rate - basins.SHALLOW_CHANCE[1]) < 0.02, high_rate


def _areas(mesh: SphereMesh, land: B, sea: B, profile: SeaProfile) -> SeaAreas:
    """``profile`` over ``sea`` and the automatic ocean over the rest, without blending."""
    region = np.where(land, -1, np.where(sea, 0, 1)).astype(np.int64)
    nodes = tuple(np.flatnonzero(region == k).astype(np.int64) for k in (0, 1))
    return SeaAreas(
        ("sea", "ocean"), ("Sea", "Ocean"), (profile, SeaProfile()), (1.0, 1.0), region, nodes,
        tuple(np.ones(len(n)) for n in nodes),
    )


@pytest.mark.parametrize("setting", ["deep-basin", "marginal-basin", "shelf-sea"])
def test_an_authored_sea_area_keeps_its_basin_from_being_drawn(
    monkeypatch: pytest.MonkeyPatch, setting: str
) -> None:
    mesh, land, coast, seas = world()
    water = ~land
    closed = seas["closed"]
    areas = _areas(mesh, land, closed, SeaProfile(setting))  # pyright: ignore[reportArgumentType]

    def floor(low: float) -> F64:
        _drawn(monkeypatch, low, 0.0)
        return -sea_floor.authored_ocean_floor(mesh, coast, water, SEED, 4, seas=areas)[0]

    drawn, undrawn = floor(1.0), floor(0.0)
    # The authored sea keeps the floor its setting gives, node for node; the open sea
    # beside it, automatic, is drawn; land is untouched.
    assert np.array_equal(drawn[closed], undrawn[closed])
    assert drawn[seas["open"]].max() < 200.0 < undrawn[seas["open"]].max()
    assert np.array_equal(drawn[land], undrawn[land]) and np.all(drawn[land] == 0)
    if setting == "shelf-sea":
        assert drawn[closed].max() <= 200.0
    else:
        assert np.median(drawn[closed]) > 1000.0
