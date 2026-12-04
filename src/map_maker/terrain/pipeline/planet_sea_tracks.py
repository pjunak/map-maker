# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Hotspot tracks on the planet's sea floor (ADR-0189, package 3).

Where a plate carried floor over a fixed plume it left a track: an aseismic ridge on floor
that was young then, a chain of edifices on a lower ridge on floor that was old, a swell
near the plume, a shallow moat beside the load, and at some old ends a head plateau. The
tracks follow the tectonic plumes (the line the volcanism stage stands its chains on) and
plumes of the sea floor's own. Their draws use the sea-floor stage seed
(``planet.sea-floor``); each track has its own stream, and every value of a track is drawn
before the mesh is read, so two meshes draw the same tracks but for draws at a gate's
edge. The fields are distances to a track's line. Depths are positive down (m).

Tracks are the sea floor's last step (``planet_sea_floor``): a load on the finished
floor, after the fabric, the basins and the shallow basins, so no later step adds to the
floor they lift or reads it, and the cap holds on the finished floor.
"""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import value_noise3
from map_maker.terrain.pipeline.planet_sea_fabric import RidgeFrame, edifice_heights, smoothstep
from map_maker.terrain.pipeline.planet_sea_features import (
    PLATEAU_ASPECT,
    PLATEAU_AXIS_GAP_M,
    PLATEAU_FADE_M,
    PLATEAU_FADE_NODES,
    PLATEAU_TAPER_M,
    PLATEAU_TOP_M,
    plateau_half_lift,
    plateau_massifs,
    towards_axis,
)
from map_maker.terrain.pipeline.planet_tectonics import Tectonics, plume_track
from map_maker.terrain.pipeline.planet_volcanism import hotspot_track_length_m

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]
type I64 = NDArray[np.int64]

# Plumes. The tectonic plumes moving faster than TRACK_MOVING_M_YR (as the volcanism stage
# takes them), and sea plumes of the floor's own at SEA_PLUMES_PER_M2 over sea at least
# SEA_PLUME_COAST_M from land, the fraction rounded by a draw. The density is 14 plumes
# over the 267.5 M km2 of such sea on a drawn world of 6,000 km radius at 3.2M nodes; its
# tracks longer than 1,500 km then number 4 / 10 / 14 (least, median, most of 20 sea
# seeds) beside Earth's about 12. A sea plume is on-ridge with
# chance ON_RIDGE_SHARE (on floor younger than ON_RIDGE_MYR, life ON_RIDGE_LIFE_MYR), else
# off-ridge (on older floor, life PLUME_LIFE_MYR); a draw whose node does not fit is
# refused.
TRACK_MOVING_M_YR = 1e-4
SEA_PLUMES_PER_M2 = 14 / 267.46e12
SEA_PLUME_COAST_M = 400e3
ON_RIDGE_SHARE = 0.3
ON_RIDGE_MYR = 5.0
ON_RIDGE_LIFE_MYR = (15.0, 60.0)
PLUME_LIFE_MYR = (40.0, 130.0)
# A track is sampled every TRACK_STEP_M along its line. It ends at the first sample on land,
# within TRACK_COAST_M of land, on floor younger than the track there less
# TRACK_YOUNGER_MYR, or (a sea plume's) on another plate; with fewer than TRACK_MIN_STEPS
# samples it is none (a sea plume's draw is then refused).
TRACK_STEP_M = 12e3
TRACK_COAST_M = 150e3
TRACK_YOUNGER_MYR = 2.0
TRACK_MIN_STEPS = 5
# The ridge: a Gaussian across the track, w = exp(-ln 2 (d / half width)^2), of relief
# RIDGE_RELIEF_M times along-track volume pulses (noise of PULSE_M and LUMP_M), half width
# RIDGE_HALF_WIDTH_M; full where the floor was younger than YOUNG_FLOOR_MYR[0] when the
# plume built it, falling to CHAIN_RIDGE_SHARE (MAJOR_RIDGE_SHARE on major tracks) of the
# relief and CHAIN_WIDTH_SHARE of the half width on floor older than YOUNG_FLOOR_MYR[1]
# then. Earth: aseismic ridges 1.4-3.2 km of relief, full width 108-456 km; Hawaii's chain
# 4.6 km with its edifices, 60 km wide at half relief, Emperor's 1.9 km and 48 km. The
# relief range and the chain's three shares are fitted on a drawn world at 3.2M nodes
# over 21 sea seeds (profiles across the tracks every 100 km, relief above each profile's
# base at 200-300 km): ridges' median 1.43 km high and 153 km wide, sea plumes' chains'
# 1.81 km and 60 km (the chain's height a little under Emperor's).
RIDGE_RELIEF_M = (2000.0, 3600.0)
RIDGE_HALF_WIDTH_M = (55e3, 120e3)
YOUNG_FLOOR_MYR = (8.0, 35.0)
CHAIN_RIDGE_SHARE = 0.6
MAJOR_RIDGE_SHARE = 0.8
CHAIN_WIDTH_SHARE = 0.4
PULSE_M = 600e3
LUMP_M = 150e3
RIDGE_REACH = 4.0  # half widths
# The swell: SWELL_M decaying with the track's age over SWELL_DECAY_MYR, Gaussian half
# width SWELL_HALF_WIDTH_M (Earth: Hawaii's 0.7 km at 100-300 km).
SWELL_M = (500.0, 1100.0)
SWELL_HALF_WIDTH_M = 450e3
SWELL_DECAY_MYR = 25.0
SWELL_REACH = 3.0  # half widths
# The moat: MOAT_SHARE of the load's relief (the chain's load, MOAT_LOAD times its ridge's
# relief, on old floor only) at MOAT_AT half widths, MOAT_WIDTH half widths wide, so
# deepest from 1.5 to 2.5 (Earth: Emperor 0.13 km beside 1.9 km; the fit above gives a
# median of 0.16 km beside chains older than 40 Myr).
MOAT_SHARE = 0.1
MOAT_LOAD = 2.0
MOAT_AT = 2.0
MOAT_WIDTH = 0.7
# Edifices, on sea plumes' tracks only (the volcanism stage stands a tectonic plume's
# chain): where the floor was old (the ridge's young weight under EDIFICE_OLD_BELOW),
# clusters of EDIFICE_CLUSTER at steps of EDIFICE_STEP_M (shorter where pulses are strong,
# by a density drawn per track), EDIFICE_JITTER_M off the line, a gap of GAP_M after a
# cluster with chance GAP_CHANCE; power-law heights over EDIFICE_H_M (exponent
# EDIFICE_H_EXPONENT), higher near the plume over EDIFICE_YOUNG_MYR, at most EDIFICE_MAX_M.
# Their shape is the fabric's seamounts'.
EDIFICE_OLD_BELOW = 0.7
EDIFICE_CLUSTER = (1, 4)
EDIFICE_STEP_M = (35e3, 110e3)
EDIFICE_JITTER_M = 12e3
EDIFICE_DENSITY_SIGMA = 0.6
EDIFICE_FIRST_M = 300e3
GAP_CHANCE = 0.3
GAP_M = (150e3, 450e3)
EDIFICE_H_M = (900.0, 4300.0)
EDIFICE_H_EXPONENT = 1.3
EDIFICE_YOUNG_MYR = 12.0
EDIFICE_MAX_M = 4800.0
# Major tracks (tectonic, or longer than MAJOR_LENGTH_M; Earth has about 12 tracks longer
# than 1,500 km, 2 to 3 in a window of 10,000 km): edifice density times MAJOR_DENSITY,
# heights times 1 + MAJOR_YOUNG_GAIN within MAJOR_YOUNG_MYR of the plume, gap chance
# MAJOR_GAP.
MAJOR_LENGTH_M = 1500e3
MAJOR_DENSITY = 1.5
MAJOR_YOUNG_GAIN = 0.3
MAJOR_YOUNG_MYR = (15.0, 25.0)
MAJOR_GAP = 0.15
# Head plateaus: at HEAD_SHARE of the tracks whose old end lies at sea over HEAD_COAST_M
# from land, a ridge-born plateau's half of HEAD_MASSIFS massifs and radius HEAD_RADIUS_M
# there, in the frame of the pair under it (none without a ridge frame).
HEAD_SHARE = 0.4
HEAD_COAST_M = 300e3
HEAD_RADIUS_M = (200e3, 450e3)
HEAD_MASSIFS = (2, 5)
# The sea floor makes no land and no shallows: what tracks lift stays CAP_M deep, reached
# smoothly over CAP_KNEE_M above it.
CAP_M = 300.0
CAP_KNEE_M = 500.0
# Streams of the sea-floor stage seed: one per sea plume draw, one per tectonic plume.
TRACK_STREAM = 0x7A3C
TECTONIC_TRACK_STREAM = 0x7A3D
TRACK_MAX_DRAWS = 5000


@dataclass(frozen=True, slots=True)
class HotspotTrack:
    """One track: ``kind`` is "tectonic", "on-ridge" or "off-ridge", ``plume`` the tectonic
    plume's index or the sea plume's draw; ``points`` its samples (unit vectors) from the
    plume to the old end and ``age_myr`` their ages; ``edifices`` and ``edifice_m`` its
    edifices' centres and heights; ``head`` its head plateau's centre (None without one)
    and ``head_nodes`` the nodes the head lifts."""

    kind: str
    plume: int
    points: F64
    age_myr: F64
    major: bool
    relief_m: float
    half_width_m: float
    edifices: F64
    edifice_m: F64
    head: F64 | None
    head_nodes: I64

    @property
    def length_m(self) -> float:
        return (len(self.points) - 1) * TRACK_STEP_M


@dataclass(slots=True)
class _Draw:
    """A track's values, every one drawn before the mesh is read."""

    relief: float
    half_width: float
    swell: float
    offset: float
    density: float
    head: bool
    head_radius: float
    head_top: float
    head_count: int
    head_aspect: float
    head_tapers: F64
    streams: tuple[int, ...]


def _draw(rng: np.random.Generator, streams: tuple[int, ...]) -> _Draw:
    return _Draw(
        rng.uniform(*RIDGE_RELIEF_M), rng.uniform(*RIDGE_HALF_WIDTH_M), rng.uniform(*SWELL_M),
        rng.random() * 100, float(np.exp(rng.normal(0.0, EDIFICE_DENSITY_SIGMA))),
        bool(rng.random() < HEAD_SHARE), float(np.exp(rng.uniform(*np.log(HEAD_RADIUS_M)))),
        rng.uniform(*PLATEAU_TOP_M), int(rng.integers(HEAD_MASSIFS[0], HEAD_MASSIFS[1] + 1)),
        float(np.exp(rng.uniform(*np.log(PLATEAU_ASPECT)))),
        rng.uniform(*PLATEAU_TAPER_M, HEAD_MASSIFS[1]), streams,
    )


def _about(points: F64, axis: F64, angle: F64) -> F64:
    """``points`` (unit) turned by ``angle`` (one per row) about the unit ``axis``."""
    c, s = np.cos(angle)[:, None], np.sin(angle)[:, None]
    return points * c + np.cross(axis, points) * s + axis * (points @ axis)[:, None] * (1 - c)


def _length(
    points: F64, age: F64, tree: KDTree, water: B, coast_m: F64, frame: RidgeFrame | None,
    plate: I64 | None,
) -> int:
    """How many samples a track keeps: up to the first (past the plume's own) on land,
    near land, on floor younger than itself or (with ``plate``) on another plate."""
    j = np.asarray(tree.query(points)[1], dtype=np.int64)
    ok = water[j] & (coast_m[j] > TRACK_COAST_M)
    if frame is not None:
        ok &= frame.age_myr[j] >= age - TRACK_YOUNGER_MYR
    if plate is not None:
        ok &= plate[j] == plate[j[0]]
    stop = np.flatnonzero(~ok[1:])
    return int(stop[0]) + 1 if len(stop) else len(points)


def _edifices(
    rng: np.random.Generator, points: F64, age: F64, young: F64, pulse: F64, major: bool,
    density: float, radius_m: float,
) -> tuple[F64, F64]:
    """Edifice centres (unit vectors) and heights (m) along a sea plume's track."""
    s = np.arange(len(points)) * TRACK_STEP_M
    centres: list[F64] = []
    heights: list[float] = []
    h0, h1 = EDIFICE_H_M
    pos = rng.uniform(0.0, EDIFICE_FIRST_M)
    while pos < s[-1]:
        k = min(int(np.searchsorted(s, pos)), len(s) - 1)
        if young[k] < EDIFICE_OLD_BELOW:
            for _ in range(int(rng.integers(EDIFICE_CLUSTER[0], EDIFICE_CLUSTER[1] + 1))):
                kk = min(k + int(rng.integers(0, 4)), len(s) - 1)
                q = points[kk] + rng.normal(0.0, EDIFICE_JITTER_M / radius_m, 3)
                h = h0 * (1 - rng.random() * (1 - (h0 / h1) ** EDIFICE_H_EXPONENT)) ** (
                    -1 / EDIFICE_H_EXPONENT
                )
                fresh = np.exp(-age[kk] / EDIFICE_YOUNG_MYR)
                if major:
                    h *= 1 + MAJOR_YOUNG_GAIN * (1 - smoothstep(age[kk], *MAJOR_YOUNG_MYR))
                h *= (0.6 + 0.4 * pulse[kk]) * (1 + 0.5 * fresh) * (1 - 0.5 * young[kk])
                centres.append(q / np.linalg.norm(q))
                heights.append(min(float(h), EDIFICE_MAX_M))
            step = rng.uniform(*EDIFICE_STEP_M) * (1.4 - 0.5 * pulse[k])
            pos += step / (density * (MAJOR_DENSITY if major else 1.0))
        else:
            pos += EDIFICE_STEP_M[0]
        if rng.random() < (MAJOR_GAP if major else GAP_CHANCE):
            pos += rng.uniform(*GAP_M)
    return np.array(centres).reshape(-1, 3), np.array(heights)


def _track_field(
    unit: F64, tree: KDTree, radius_m: float, points: F64, ridge: F64, width: F64,
    swell: F64, moat: F64,
) -> tuple[I64, F64]:
    """The nodes near a track and its ridge, swell and moat there (m, up), each from the
    track's nearest sample."""
    reach = max(RIDGE_REACH * float(width.max()), SWELL_REACH * SWELL_HALF_WIDTH_M)
    stride = max(1, int(0.5 * reach / TRACK_STEP_M))
    chord = 2 * np.sin(min(reach / radius_m, np.pi) / 2)
    near = tree.query_ball_point(points[::stride], chord * 1.01 + 0.5 * reach / radius_m)
    idx = np.unique(np.concatenate([np.asarray(n, dtype=np.int64) for n in near]))
    gap, k = KDTree(points).query(unit[idx], distance_upper_bound=chord)
    keep = np.isfinite(gap)
    idx, gap, k = idx[keep], gap[keep], k[keep]
    d = 2 * radius_m * np.arcsin(np.clip(gap / 2, 0, 1))
    w = width[k]
    up = (
        ridge[k] * np.exp(-np.log(2) * (d / w) ** 2)
        + swell[k] * np.exp(-((d / SWELL_HALF_WIDTH_M) ** 2))
        - moat[k] * np.exp(-(((d - MOAT_AT * w) / (MOAT_WIDTH * w)) ** 2))
    )
    return idx, up


def hotspot_tracks(
    mesh: SphereMesh,
    water: B,
    depth: F64,
    frame: RidgeFrame | None,
    coast_m: F64,
    plates: Tectonics,
    kept: F64,
    sea_seed: int,
) -> tuple[F64, tuple[HotspotTrack, ...], dict[str, int]]:
    """The floor with hotspot tracks, the tracks, and why sea plume draws were refused.

    Tectonic plumes keep ``plume_track``'s line and the volcanism stage's length; a sea
    plume's track is the small circle about its plate's rotation pole through the plume,
    its age the distance over the plate's speed there. A track's change at a node is the
    largest in size of all tracks' there, its edifices added; a head plateau lifts as far
    as its own. The change is scaled by ``kept``; lifted floor stays CAP_M deep and is
    never deepened by the cap; land is untouched. With no ridge frame the floor counts as
    old: no track ends for age, no plume is on-ridge and no head plateau is built.
    """
    unit = mesh.xyz / np.linalg.norm(mesh.xyz, axis=1)[:, None]
    tree = KDTree(unit)
    radius = mesh.radius_m
    refused: dict[str, int] = {}
    plans: list[tuple[str, int, F64, F64, _Draw]] = []
    for index in range(len(plates.plumes)):
        speed = float(plates.plume_speed_m_yr[index])
        if speed < TRACK_MOVING_M_YR:
            continue
        rng = np.random.default_rng([sea_seed, TECTONIC_TRACK_STREAM, index])
        values = _draw(rng, (sea_seed, TECTONIC_TRACK_STREAM, index))
        along = np.arange(0.0, hotspot_track_length_m(speed), TRACK_STEP_M)
        points = plume_track(plates, index, along, radius)
        points /= np.linalg.norm(points, axis=1)[:, None]
        age = along / speed / 1e6
        n = _length(points, age, tree, water, coast_m, frame, None)
        if n >= TRACK_MIN_STEPS:
            plans.append(("tectonic", index, points[:n], age[:n], values))
    far = water & (coast_m >= SEA_PLUME_COAST_M)
    expected = SEA_PLUMES_PER_M2 * float(mesh.area_m2[far].sum())
    count = int(expected) + int(
        np.random.default_rng([sea_seed, TRACK_STREAM]).random() < expected % 1
    )
    accepted = 0
    for draw in range(TRACK_MAX_DRAWS):
        if accepted == count:
            break
        rng = np.random.default_rng([sea_seed, TRACK_STREAM, draw])
        plume = rng.standard_normal(3)
        plume /= np.linalg.norm(plume)
        on_ridge = bool(rng.random() < ON_RIDGE_SHARE)
        life = rng.uniform(*(ON_RIDGE_LIFE_MYR if on_ridge else PLUME_LIFE_MYR))
        values = _draw(rng, (sea_seed, TRACK_STREAM, draw))
        i = int(tree.query(plume)[1])
        young = frame is not None and float(frame.age_myr[i]) < ON_RIDGE_MYR
        omega = plates.rotation[int(plates.plate[i])]
        spin = float(np.linalg.norm(omega))
        # The track starts at the plume itself, not at its node, so meshes share it.
        speed = radius * float(np.linalg.norm(np.cross(omega, plume)))
        why = (
            "near land" if not far[i]
            else "no ridge frame" if on_ridge and frame is None
            else "old floor for on-ridge" if on_ridge and not young
            else "young floor for off-ridge" if not on_ridge and young
            else "still plate" if speed < TRACK_MOVING_M_YR
            else ""
        )
        if not why:
            age = np.arange(0.0, life * 1e6 * speed, TRACK_STEP_M) / speed / 1e6
            points = _about(np.tile(plume, (len(age), 1)), omega / spin, spin * age * 1e6)
            n = _length(points, age, tree, water, coast_m, frame, plates.plate)
            if n >= TRACK_MIN_STEPS:
                kind = "on-ridge" if on_ridge else "off-ridge"
                plans.append((kind, draw, points[:n], age[:n], values))
                accepted += 1
                continue
            why = "short track"
        refused[why] = refused.get(why, 0) + 1
    change = np.zeros(mesh.size)
    head_lift = np.zeros(mesh.size)
    tracks: list[HotspotTrack] = []
    all_centres: list[F64] = []
    all_heights: list[F64] = []
    spacing = float(np.sqrt(mesh.area_m2.mean()))
    fade = max(PLATEAU_FADE_M, PLATEAU_FADE_NODES * spacing)
    for kind, plume, points, age, v in plans:
        n = len(points)
        s = np.arange(n) * TRACK_STEP_M
        j = np.asarray(tree.query(points)[1], dtype=np.int64)
        built_on = (
            np.full(n, np.inf) if frame is None else frame.age_myr[j] - age
        )  # the floor's age when the plume built it
        young = 1 - smoothstep(built_on, *YOUNG_FLOOR_MYR)
        zeros = np.zeros(n)
        pulse = 0.15 + 1.1 * smoothstep(
            value_noise3(np.c_[s / PULSE_M, zeros + v.offset, zeros], sea_seed + 3203),
            -0.5, 0.5,
        )
        pulse *= 0.55 + 0.45 * smoothstep(
            value_noise3(np.c_[s / LUMP_M, zeros + v.offset, zeros + 1], sea_seed + 3204),
            -0.6, 0.6,
        )
        major = kind == "tectonic" or bool(s[-1] >= MAJOR_LENGTH_M)
        share = MAJOR_RIDGE_SHARE if major else CHAIN_RIDGE_SHARE
        ridge = v.relief * pulse * (young + (1 - young) * share)
        width = v.half_width * (CHAIN_WIDTH_SHARE + (1 - CHAIN_WIDTH_SHARE) * young) * (
            0.7 + 0.3 * pulse
        )
        swell = v.swell * np.exp(-age / SWELL_DECAY_MYR)
        moat = MOAT_SHARE * MOAT_LOAD * v.relief * pulse * (1 - young)
        idx, up = _track_field(unit, tree, radius, points, ridge, width, swell, moat)
        change[idx] = np.where(np.abs(up) > np.abs(change[idx]), up, change[idx])
        centres, heights = np.zeros((0, 3)), np.zeros(0)
        if kind != "tectonic":
            centres, heights = _edifices(
                np.random.default_rng([*v.streams, 1]), points, age, young, pulse, major,
                v.density, radius,
            )
            all_centres.append(centres)
            all_heights.append(heights)
        head: F64 | None = None
        head_nodes = np.zeros(0, dtype=np.int64)
        end = int(j[-1])
        if frame is not None and v.head and coast_m[end] > HEAD_COAST_M:
            centre = points[-1]
            head = centre
            pole = frame.pole[end] / np.linalg.norm(frame.pole[end])
            side = 1.0 if frame.across_m[end] >= 0 else -1.0
            scale = radius * max(np.sqrt(max(1 - float(centre @ pole) ** 2, 0.0)), 0.2)
            gap = max(abs(float(frame.across_m[end])) - PLATEAU_AXIS_GAP_M, 0.0)
            massifs = plateau_massifs(
                np.random.default_rng([*v.streams, 2]), v.head_radius, v.head_count,
                v.head_aspect, gap,
            )
            half = (centre, pole, towards_axis(tree, frame, centre, pole, scale), side,
                    float(frame.pair[end]))
            idx, up, _ = plateau_half_lift(
                unit, tree, radius, water, depth, frame, half, massifs, v.head_top,
                v.head_tapers[: v.head_count], sea_seed, fade,
            )
            head_lift[idx] = np.maximum(head_lift[idx], up)
            head_nodes = idx[up > 0]
        tracks.append(HotspotTrack(
            kind, plume, points, age, major, v.relief, v.half_width, centres, heights, head,
            head_nodes,
        ))
    if all_centres:
        change += edifice_heights(
            mesh, tree, np.concatenate(all_centres), np.concatenate(all_heights)
        )
    # A head plateau lifts as far as its own lift where that is more than the tracks'.
    change = np.where(head_lift > np.maximum(change, 0.0), head_lift, change)
    lift = np.where(water, kept * change, 0.0)
    raised = depth - lift
    capped = np.where(
        raised < CAP_M + CAP_KNEE_M,
        CAP_M + CAP_KNEE_M * np.exp(np.minimum(raised - CAP_M, CAP_KNEE_M) / CAP_KNEE_M - 1),
        raised,
    )
    return np.where(lift > 0, np.minimum(depth, capped), raised), tuple(tracks), refused
