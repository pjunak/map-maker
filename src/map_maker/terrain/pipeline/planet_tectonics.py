# pyright: reportUnknownArgumentType=false, reportUnknownVariableType=false
# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
"""Procedural plate tectonics that place belts, active margins, trenches and rifts.

A light version of plate-driven terrain (after Cortial et al. 2019, "Procedural
Tectonic Planets"): the sphere is split into plates (a noise-warped Voronoi of
random seeds), each rotating about its own Euler pole at Earth-like rates. The
relative velocity across each boundary says what happens there:

* convergent boundaries inside continents raise collision orogens, with a
  plateau on the overriding side (Himalaya and Tibet);
* divergent boundaries inside continents open rift valleys (East Africa, Rhine);
* coasts on a plate's leading edge, where the continent moves towards the sea,
  become active margins with coastal ranges and offshore trenches (Andes), and
  trailing edges stay passive (Inman and Nordstrom 1971).

Older sets of plates, long since welded, leave sutures the same way: old orogens
and minor belts follow those (``fossil_sutures``).

Each node sees its nearest boundary. Where that changes, between two boundaries
of one plate, the closing rate is blended and whatever depends on the side of
the boundary fades out, so nothing ends at the straight line between them.

The authored coastline stays authoritative: plates never move land, they only
decide where tectonic uplift and subsidence act.
"""

from collections.abc import Callable
from dataclasses import dataclass
from itertools import chain
from math import sqrt

import numpy as np
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_climate import surface_gradient, tangent_frame
from map_maker.terrain.pipeline.planet_kernels import multi_source_nearest
from map_maker.terrain.pipeline.planet_mesh import SphereMesh, land_smoother
from map_maker.terrain.pipeline.planet_noise import fbm3

type F64 = NDArray[np.float64]
type I64 = NDArray[np.int64]
type B = NDArray[np.bool_]

PLATE_COUNT = 18
PLUME_COUNT = 8
# Euler-pole angular speeds (degrees per million years): Earth's plates move at
# 0.2-1.3 deg/Myr, i.e. 1-10 cm/yr at the equator of their pole.
MIN_ROTATION_DEG_MYR = 0.25
MAX_ROTATION_DEG_MYR = 1.1
SECONDS_PER_MYR = 1e6
# Where a node's nearest boundary changes, the closing rate is blended over
# SEAM_BLEND_M, and the side of the boundary stops mattering within
# SEAM_FADE_M of the change, a width that itself varies by as much again.
SEAM_BLEND_M = 100e3
SEAM_FADE_M = 120e3
# The closing rate the belts follow is a Gaussian mean along the boundary of one plate
# pair, BELT_CLOSING_ALONG_M at half height, and on a convergent stretch it stays at
# least BELT_CLOSING_FLOOR of the plates' relative speed: an oblique stretch still
# builds its range, as Earth's ranges run on along oblique margins. With the rate of
# each boundary node, belts broke into pieces where the boundary bent, and ranges ran
# on at 400 km a fifth less often than Earth's (continuity on the 225k mesh, R11: 35
# against 43; 41 / 43 on two seeds with the smoothed rate, the margins of
# MARGIN_LEADING_ALONG_M and the forcing's crest).
BELT_CLOSING_ALONG_M = 500e3
BELT_CLOSING_FLOOR = 0.25
# The margin ranges follow a coast's leading edge as a Gaussian mean along the coast
# (MARGIN_LEADING_ALONG_M at half height, same landmass, seaward directions agreeing),
# rank-matched to the unsmoothed push so the gate keeps its share of the coast.
MARGIN_LEADING_ALONG_M = 500e3
# Points of a Gaussian mean along a line looked up at a time (memory per chunk).
_ALONG_CHUNK = 4000


@dataclass(frozen=True, slots=True)
class Tectonics:
    plate: I64  # plate index per node
    velocity_east: F64  # m/yr
    velocity_north: F64  # m/yr
    boundary_m: F64  # distance to the nearest plate boundary
    across_m: F64  # signed distance across that boundary, positive on its foreland side
    convergence: F64  # closing rate at that boundary (m/yr), negative where it opens
    # The closing rate the forcing's belts and rifts follow (m/yr): smoothed along the
    # boundary and floored on convergent stretches (BELT_CLOSING_ALONG_M).
    belt_convergence: F64
    leading: F64  # 0..1 leading-edge strength of the nearest coast (active margin)
    plumes: F64  # (k, 3) fixed mantle-plume (hotspot) positions
    plume_heading: F64  # (k, 3) unit tangent of plate motion over each plume (0 if still)
    plume_speed_m_yr: F64  # plate speed over each plume
    rotation: F64  # (plates, 3) angular velocity vector of each plate (rad/yr)
    across_plate: I64  # plate on the far side of the nearest boundary
    side: F64  # 0..1 weight of what differs across the boundary; 0 where the nearest one changes


@dataclass(frozen=True, slots=True)
class Sutures:
    """Boundaries of an older set of plates, as each node sees its nearest one."""

    across_m: F64  # signed distance across the suture
    convergence: F64  # the rate (m/yr) at which it closed
    side: F64  # as ``Tectonics.side``


@dataclass(frozen=True, slots=True)
class _Boundaries:
    velocity: F64  # (n, 3) surface velocity (m/yr)
    distance: F64
    across: F64
    convergence: F64
    belt_convergence: F64
    side: F64
    far: I64


def _plates(mesh: SphereMesh, rng: np.random.Generator, count: int, seed: int) -> tuple[I64, F64]:
    """Plate index per node and each plate's angular velocity (rad/yr)."""
    centres = rng.normal(size=(count, 3))
    centres /= np.linalg.norm(centres, axis=1)[:, None]
    poles = rng.normal(size=(count, 3))
    poles /= np.linalg.norm(poles, axis=1)[:, None]
    speed = np.deg2rad(rng.uniform(MIN_ROTATION_DEG_MYR, MAX_ROTATION_DEG_MYR, count))
    omega = poles * (speed / SECONDS_PER_MYR * 1.0)[:, None]  # rad/yr

    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    middle = 0.5 * (mesh.xyz[src] + mesh.xyz[mesh.nbr])
    # Plate boundaries bend and step like real ones instead of tracing great
    # circles, at a scale that follows the size of the plates: smaller plates
    # otherwise meet along ruled lines with sharp corners.
    frequency = 5.0 * sqrt(count / PLATE_COUNT)
    warped = mesh.length_m * np.exp(0.7 * fbm3(middle, seed + 4141, 4, frequency))
    seeds = np.array([int(np.argmax(mesh.xyz @ c)) for c in centres], dtype=np.int64)
    _, plate = multi_source_nearest(
        seeds, np.arange(count, dtype=np.int64), mesh.ptr, mesh.nbr, warped
    )
    # A node the walk over the mesh did not reach takes the plate whose centre is
    # nearest. Only those nodes are looked up: for every node it is a table of nodes by
    # plates, 10.7 GiB for the 450 terranes of a 3.2M-node mesh.
    missed = np.flatnonzero(plate < 0)
    if missed.size:
        plate[missed] = np.argmax(mesh.xyz[missed] @ centres.T, axis=1)
    return plate, omega


def _boundaries(
    mesh: SphereMesh, plate: I64, omega: F64, seed: int, belts: bool = False
) -> _Boundaries:
    """What each node sees of its nearest plate boundary.

    With ``belts`` the closing rate the belts follow is worked out as well
    (BELT_CLOSING_ALONG_M); otherwise it is the closing rate itself.
    """
    # Surface velocity v = omega x r (m/yr).
    velocity = np.cross(omega[plate], mesh.xyz) * mesh.radius_m
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    crossing = plate[src] != plate[mesh.nbr]
    a, b = src[crossing], mesh.nbr[crossing]
    normal = mesh.xyz[b] - mesh.xyz[a]
    normal -= np.einsum("ij,ij->i", normal, mesh.xyz[a])[:, None] * mesh.xyz[a]
    normal /= np.maximum(np.linalg.norm(normal, axis=1), 1e-15)[:, None]
    relative = velocity[a] - velocity[b]
    closing: F64 = np.einsum("ij,ij->i", relative, normal)
    boundary_nodes = np.unique(a)
    convergence_at = np.zeros(mesh.size)
    count = np.zeros(mesh.size)
    np.add.at(convergence_at, a, closing)
    np.add.at(count, a, 1.0)
    convergence_at /= np.maximum(count, 1.0)
    other = np.full(mesh.size, -1, dtype=np.int64)
    other[a] = plate[b]
    belt_at = convergence_at
    if belts and len(boundary_nodes):
        speed_at = np.zeros(mesh.size)
        np.add.at(speed_at, a, np.linalg.norm(relative, axis=1))
        speed_at /= np.maximum(count, 1.0)
        nodes = boundary_nodes
        low = np.minimum(plate[nodes], other[nodes])
        node_pair = low * (len(omega) + 1) + np.maximum(plate[nodes], other[nodes])
        rate, speed = _gaussian_along(
            mesh.xyz[nodes],
            mesh.radius_m,
            (convergence_at[nodes], speed_at[nodes]),
            BELT_CLOSING_ALONG_M,
            lambda i, j: node_pair[i] == node_pair[j],
        )
        belt_at = convergence_at.copy()
        belt_at[nodes] = np.where(rate > 0, np.maximum(rate, BELT_CLOSING_FLOOR * speed), rate)

    distance, label = multi_source_nearest(
        boundary_nodes, boundary_nodes, mesh.ptr, mesh.nbr, mesh.length_m
    )
    label = np.maximum(label, 0)
    # Which side of a boundary is the foreland (down-going plate) is a property
    # of the plate pair; the overriding side carries the plateau.
    pair_low = np.minimum(plate[label], other[label])
    pair_high = np.maximum(plate[label], other[label])
    foreland = np.where((pair_low * 7 + pair_high * 13 + seed) % 2 == 0, pair_low, pair_high)
    across = np.where(plate == foreland, distance, -distance)
    far = np.where(plate == plate[label], other[label], plate[label])

    # A seam runs where neighbours see boundaries of different plate pairs. The
    # closing rate and the foreland side both jump there.
    pair = pair_low * (len(omega) + 1) + pair_high
    seam_nodes = np.unique(src[pair[src] != pair[mesh.nbr]])
    seam_m, _ = multi_source_nearest(seam_nodes, seam_nodes, mesh.ptr, mesh.nbr, mesh.length_m)
    wobble = SEAM_FADE_M * (0.5 + 0.5 * fbm3(mesh.xyz, seed + 4242, 3, 12.0))
    t = np.clip((seam_m - wobble) / SEAM_FADE_M, 0.0, 1.0)
    blend = land_smoother(mesh, np.ones(mesh.size, dtype=np.bool_), SEAM_BLEND_M)
    convergence = blend(convergence_at[label])
    return _Boundaries(
        velocity,
        distance,
        across,
        convergence,
        blend(belt_at[label]) if belt_at is not convergence_at else convergence,
        t * t * (3 - 2 * t),
        far,
    )


def _gaussian_along(
    xyz: F64,
    radius_m: float,
    values: tuple[F64, ...],
    length_m: float,
    joined: Callable[[I64, I64], B],
) -> tuple[F64, ...]:
    """Gaussian means of ``values`` at each point (``length_m`` at half height).

    The mean is taken over the points within 1.5 ``length_m`` (chord) for which
    ``joined(i, j)`` holds; every point joins itself.
    """
    sigma = length_m / 2.355
    tree = KDTree(xyz)
    reach = 1.5 * length_m / radius_m
    n = len(xyz)
    weight = np.zeros(n)
    sums = [np.zeros(n) for _ in values]
    for start in range(0, n, _ALONG_CHUNK):
        found = tree.query_ball_point(xyz[start : start + _ALONG_CHUNK], reach)
        sizes = np.fromiter((len(f) for f in found), dtype=np.int64, count=len(found))
        j = np.fromiter(chain.from_iterable(found), dtype=np.int64, count=int(sizes.sum()))
        i = np.repeat(np.arange(start, start + len(found)), sizes)
        keep = joined(i, j)
        i, j = i[keep], j[keep]
        chord = np.linalg.norm(xyz[i] - xyz[j], axis=1) * radius_m
        w = np.exp(-0.5 * (chord / sigma) ** 2)
        weight += np.bincount(i, w, minlength=n)
        for total, value in zip(sums, values, strict=True):
            total += np.bincount(i, w * value[j], minlength=n)
    return tuple(total / weight for total in sums)


def plate_tectonics(mesh: SphereMesh, land: B, coast_m: F64, seed: int) -> Tectonics:
    rng = np.random.default_rng([seed, 4040])
    plate, omega = _plates(mesh, rng, PLATE_COUNT, seed)
    at = _boundaries(mesh, plate, omega, seed, belts=True)
    velocity = at.velocity
    east, north = tangent_frame(mesh.xyz)
    v_east = np.einsum("ij,ij->i", velocity, east)
    v_north = np.einsum("ij,ij->i", velocity, north)

    leading = _leading_edges(mesh, land, coast_m, v_east, v_north, east, north)
    plumes = rng.normal(size=(PLUME_COUNT, 3))
    plumes /= np.linalg.norm(plumes, axis=1)[:, None]
    over = np.argmax(plumes @ mesh.xyz.T, axis=1)
    motion = velocity[over] - np.einsum("ij,ij->i", velocity[over], plumes)[:, None] * plumes
    speed = np.linalg.norm(motion, axis=1)
    heading = motion / np.maximum(speed, 1e-12)[:, None]
    return Tectonics(
        plate, v_east, v_north, at.distance, at.across, at.convergence, at.belt_convergence,
        leading, plumes, heading, speed, omega, at.far, at.side,
    )


def fossil_sutures(mesh: SphereMesh, seed: int, count: int, generation: int) -> Sutures:
    """Sutures of ``count`` older plates; each ``generation`` (1, 2, ...) is its own set.

    Plates that closed on each other and welded leave their boundary as a suture.
    Like any plate boundary it runs as open arcs between junctions, and a plate
    closes on its neighbours along part of its edge only, so belts placed on
    sutures by their closing rate do not coil and seldom run all the way round
    a plate (about one plate in a hundred, as mountains ring the Tarim basin).
    """
    rng = np.random.default_rng([seed, 4040 + generation])
    plate, omega = _plates(mesh, rng, count, seed + 31 * generation)
    at = _boundaries(mesh, plate, omega, seed + 31 * generation)
    return Sutures(at.across, at.convergence, at.side)


def plume_track(plates: Tectonics, index: int, distance_m: F64, radius_m: float) -> F64:
    """Points ``distance_m`` along a hotspot track: older crust rides with the plate."""
    angle = np.asarray(distance_m, dtype=np.float64) / radius_m
    plume, heading = plates.plumes[index], plates.plume_heading[index]
    return np.cos(angle)[:, None] * plume + np.sin(angle)[:, None] * heading


def _seaward_push(
    mesh: SphereMesh, coast_m: F64, v_east: F64, v_north: F64, east: F64, north: F64
) -> tuple[F64, F64, F64]:
    """How fast the plate drives land seaward (4 cm/yr -> 1), and the seaward direction."""
    gradient_east, gradient_north = surface_gradient(mesh, coast_m, east, north)
    norm = np.maximum(np.hypot(gradient_east, gradient_north), 1e-12)
    # On land, coast distance grows inland, so -grad points to the sea.
    seaward_east, seaward_north = -gradient_east / norm, -gradient_north / norm
    push = (v_east * seaward_east + v_north * seaward_north) / 0.04
    return push, seaward_east, seaward_north


def _coastal_nodes(mesh: SphereMesh, land: B) -> I64:
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    return np.unique(src[land[src] & ~land[mesh.nbr]])


def _spread_from_coast(mesh: SphereMesh, coastal: I64, push: F64) -> F64:
    """``push`` of the nearest coastal node, clipped to 0..1."""
    _, label = multi_source_nearest(coastal, coastal, mesh.ptr, mesh.nbr, mesh.length_m)
    return np.clip(push[np.maximum(label, 0)], 0.0, 1.0)


def _leading_edges(
    mesh: SphereMesh, land: B, coast_m: F64, v_east: F64, v_north: F64, east: F64, north: F64
) -> F64:
    """How strongly each coast's plate drives its land seaward (0..1), spread from the coast."""
    push, _, _ = _seaward_push(mesh, coast_m, v_east, v_north, east, north)
    coastal = _coastal_nodes(mesh, land)
    if not len(coastal):
        return np.zeros(mesh.size)
    return _spread_from_coast(mesh, coastal, push)


def margin_leading(mesh: SphereMesh, land: B, coast_m: F64, plates: Tectonics) -> F64:
    """Leading-edge strength (0..1) the margin ranges follow, of the coast of ``land``.

    The forcing passes a smoothed coast. The push of each coastal node is its Gaussian
    mean along the coast (MARGIN_LEADING_ALONG_M) over the coastal nodes of the same
    landmass whose seaward directions agree, then takes the place of the same rank in
    the unsmoothed push, and spreads inland from the nearest coastal node.
    """
    coastal = _coastal_nodes(mesh, land)
    if not len(coastal):
        return np.zeros(mesh.size)
    east, north = tangent_frame(mesh.xyz)
    push, seaward_east, seaward_north = _seaward_push(
        mesh, coast_m, plates.velocity_east, plates.velocity_north, east, north
    )
    src = np.repeat(np.arange(mesh.size), np.diff(mesh.ptr))
    link = land[src] & land[mesh.nbr]
    _, landmass = connected_components(
        coo_matrix(
            (np.ones(int(link.sum())), (src[link], mesh.nbr[link])), shape=(mesh.size, mesh.size)
        ),
        directed=False,
    )
    seaward = (
        seaward_east[coastal, None] * east[coastal] + seaward_north[coastal, None] * north[coastal]
    )
    mass = landmass[coastal]
    raw = push[coastal]

    def joined(i: I64, j: I64) -> B:
        agree: F64 = np.einsum("ij,ij->i", seaward[i], seaward[j])
        return (mass[i] == mass[j]) & (agree > 0)

    (smooth,) = _gaussian_along(
        mesh.xyz[coastal], mesh.radius_m, (raw,), MARGIN_LEADING_ALONG_M, joined
    )
    matched = np.empty(len(coastal))
    matched[np.argsort(smooth, kind="stable")] = np.sort(raw)
    push = push.copy()
    push[coastal] = matched
    return _spread_from_coast(mesh, coastal, push)
