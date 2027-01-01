# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""The deep sea floor drawn in the frame of the plates (ADR-0189).

Each sea node has a ridge frame: its signed distance across the axis of the ridge
segment that made it, its colatitude about the ridge pair's relative pole (flow lines are
small circles about that pole), its age, the local full opening rate and the first-order
segment it belongs to. On that frame the floor gets Earth's texture at the planet's mesh:

- a fabric of second-order discontinuity traces along the flow, with isochron-parallel
  abyssal hills between them, whose band rms follows Earth's by full spreading rate;
- fracture zones on small circles about the pair's pole, at the age step between
  segments;
- axial relief by rate: a rift valley with broken crests on slow ridges, a smooth high on
  fast ones;
- plains: fabric deeper than a pond level is filled and what stands above it is draped,
  more so on old floor near passive margins;
- seamounts: Gaussian edifices in provinces streaked along the flow, part of them in
  chains along the flow.

Geometry (segments, offsets) stays on the forcing seed; the texture uses the sea-floor
stage seed. Depths are positive down (m). The constants and their Earth sources are in
the report ``docs/research/sea-and-coast/2026-12-03-sea-floor-in-the-plate-frame.md``;
widths tied to the mesh are given in mesh spacings.
"""

from dataclasses import dataclass
from math import ceil

import numpy as np
from numpy.typing import NDArray
from scipy.spatial import KDTree

from map_maker.terrain.pipeline.planet_mesh import SphereMesh
from map_maker.terrain.pipeline.planet_noise import fbm3, value_noise3

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

# First-order segments between transform faults (m) and their largest sideways offset (m).
# Segments are indexed by each node's own colatitude about its pair's pole, so fracture
# zones run along small circles, as on Earth (Morgan 1968).
TRANSFORM_SPACING_M = 300e3
TRANSFORM_OFFSET_M = 120e3
MAX_SEA_FLOOR_AGE_MYR = 200.0
# Transforms and second-order traces die out on ultraslow ridges (Dick et al. 2003): full
# rates (m/yr) over which they fade in.
ULTRASLOW_M_YR = (0.012, 0.020)

# Fabric amplitude: Earth's 24-160 km band rms on young flanks far from land, 161 m at the
# Mid-Atlantic Ridge (34 mm/yr full rate) and 103 m at the East Pacific Rise (154 mm/yr),
# interpolated in log rate and held outside; times FABRIC_GAIN for the power the mesh and
# a map's rasteriser lose.
FABRIC_RATE_M_YR = (0.034, 0.154)
FABRIC_RMS_M = (161.0, 103.0)
FABRIC_GAIN = 1.2
# The fabric fades in over this distance past the shelf edge (m).
FABRIC_PAST_M = (50e3, 250e3)
# Second-order traces (measured on Earth's 12 km mesh): spacing by the pair's median rate,
# slow to fast, a jitter as a share of it, a wander of TRACE_WANDER_M over
# TRACE_WANDER_SCALE_M of spreading, on and off along the flow at TRACE_LIFE_M, strength
# varying at TRACE_STRENGTH_SCALE_M; trough w in mesh spacings and a crest of TRACE_CREST
# on one side at 1.7 w.
TRACE_SPACING_M = (55e3, 70e3)
TRACE_JITTER = 0.35
TRACE_WANDER_M = 40e3
TRACE_WANDER_SCALE_M = 300e3
TRACE_LIFE_M = 900e3
TRACE_STRENGTH_SCALE_M = 350e3
TRACE_WIDTH_SPACINGS = 1.3
TRACE_CREST = 0.3
TRACE_CREST_AT = 1.7
# Traces fade where the flow line curves tightly: its radius R |tan theta| below this (m).
CURVE_FADE_M = (2000e3, 4000e3)
# Abyssal hills between the traces: correlation across / along the axis (Goff aspect about
# 4), at REMAINDER_SHARE of the traces' rms; where traces are off an isotropic remainder
# (ISOTROPIC_M) stands in and the whole is lowered by OFF_LOWER.
HILL_ACROSS_M = 25e3
HILL_ALONG_M = 110e3
ISOTROPIC_M = 45e3
REMAINDER_SHARE = 0.4
OFF_LOWER = 0.3
# Rough and smooth crust: amplitude modulated at PATCH_M within PATCH_RANGE.
PATCH_M = 600e3
PATCH_RANGE = (0.6, 1.4)

# Axial relief (Macdonald; Small 1994): a rift valley of VALLEY_M at VALLEY_FULL_AT_M_YR
# full rate, none at VALLEY_GONE_M_YR, deeper towards segment ends and at second-order
# traces; crests at CREST_AT_SPACINGS broken along the axis; an axial high of HIGH_M rising
# over HIGH_FROM_M_YR. Drawn beyond AXIS_PAST_M past the shelf edge.
VALLEY_M = 1500.0
VALLEY_FULL_AT_M_YR = 0.025
VALLEY_GONE_M_YR = 0.070
VALLEY_WIDTH_SPACINGS = 2.0
CREST_AT_SPACINGS = 4.5
CREST_SHARE = 0.35
HIGH_M = 300.0
HIGH_FROM_M_YR = (0.060, 0.090)
HIGH_WIDTH_SPACINGS = 2.5
SEGMENT_END_DEEPENING = 0.3
AXIS_TRACE_DEEPENING = 0.35
AXIS_PAST_M = 80e3

# Fracture zones: a trough straddling the age step, full on the older side, and a ridge of
# FZ_RIDGE_SHARE of it on that side; as prominent as the offset contrast (``jump``).
FRACTURE_TROUGH_M = 650.0
FZ_WIDTH_SPACINGS = 2.2
FZ_YOUNG_SHARE = 0.35
FZ_RIDGE_SHARE = 0.45
FZ_RIDGE_AT_SPACINGS = 4.5

# Plains: fabric deeper than POND_LEVEL sigma is filled, at P = 0 and P = 1, and relief
# above the fill draped by POND_DRAPE P. P rises with age over POND_AGE_MYR, falls with
# coast distance over POND_COAST_M, takes 0.9 of the continental rise within POND_RISE_M
# past the shelf edge, and holds only on passive floor, PASSIVE_FROM_TRENCH_M from a
# trench deeper than PASSIVE_TRENCH_M (flat shares measured on ETOPO with Seton ages).
POND_AGE_MYR = (40.0, 100.0)
POND_COAST_M = (1200e3, 2200e3)
POND_RISE_M = (250e3, 700e3)
POND_LEVEL = (3.0, -1.0)
POND_DRAPE = 0.4
PASSIVE_FROM_TRENCH_M = (400e3, 1000e3)
PASSIVE_TRENCH_M = 1500.0

# Seamounts (Earth's 10,000 km windows on the 12 km mesh): SEAMOUNT_PER_1E6_KM2 edifices
# per 10^6 km^2 of sea more than SEAMOUNT_PAST_M past the shelf edge, heights a power law
# over SEAMOUNT_H_M, Gaussian sigma SEAMOUNT_SIGMA_SPACINGS (h / 2 km)^0.3. They stand in
# provinces (PROVINCE_SHARE of the far sea; blobs of PROVINCE_M and streaks along the flow),
# denser on old floor, CHAIN_SHARE of them in chains along the flow, and in weak clusters
# near slow axes.
SEAMOUNT_PER_1E6_KM2 = 16.0
SEAMOUNT_PAST_M = 250e3
SEAMOUNT_H_M = (1200.0, 5000.0)
SEAMOUNT_H_EXPONENT = 1.6
SEAMOUNT_SIGMA_SPACINGS = 1.4
PROVINCE_M = 700e3
PROVINCE_STREAK_M = (120e3, 900e3)
PROVINCE_SHARE = 0.12
CHAIN_SHARE = 0.5
CHAIN_STEP_M = (20e3, 80e3)
CHAIN_JITTER_M = 15e3
CHAIN_LENGTH = (3, 10)
NEAR_SLOW_WEIGHT = 0.12
NEAR_AXIS_MYR = 8.0
NEAR_SLOW_M_YR = 0.045
# The sea's mean weight counts as at least this, which bounds the candidates drawn.
MIN_MEAN_WEIGHT = 0.05


def smoothstep(x: F64, a: float | F64, b: float | F64) -> F64:
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


@dataclass(frozen=True, slots=True)
class RidgeFrame:
    """Per node, the spreading frame of the ridge pair that made its crust.

    ``across_m`` is the signed distance from its segment's axis (isochrons are its
    contours) and ``age_myr`` follows from it; ``along_m`` is the radius times the node's
    colatitude about the pair's relative pole ``pole`` (unit vectors; flow lines are its
    contours); ``rate_m_yr`` the local full opening rate; ``pair`` the pair's id;
    ``segment`` the first-order segment, ``edge_m`` the distance to its nearer edge along
    the pole coordinate, ``older`` whether the node is on the older side of that edge and
    ``jump`` the 0..1 prominence of the fracture zone there.
    """

    age_myr: F64
    across_m: F64
    along_m: F64
    rate_m_yr: F64
    pair: F64
    segment: F64
    edge_m: F64
    older: B
    jump: F64
    pole: F64


def ridge_frame(
    xyz: F64, radius_m: float, pole: F64, pair: F64, signed_m: F64, rate_m_yr: F64,
    half_rate_m_yr: float, seed: int,
) -> RidgeFrame:
    """The ridge frame from each node's pair pole, pair id, signed distance from the ridge
    (m) and local full rate; ``half_rate_m_yr`` turns distance into age (one rate keeps the
    age continuous where the nearest ridge changes); ``seed`` is the forcing seed.

    Segment lengths vary (about 100-500 km); each segment's axis shifts by its own offset,
    and the age step this makes travels with the plates as a fracture zone.
    """
    zeros = np.zeros(len(xyz))
    along = radius_m * np.arccos(np.clip(np.einsum("ij,ij->i", xyz, pole), -1, 1))
    u = along / TRANSFORM_SPACING_M
    u = u + 0.45 * value_noise3(np.c_[0.37 * u, pair, zeros + 0.5], seed + 1702)
    segment = np.floor(u)
    share = u - segment
    offset = TRANSFORM_OFFSET_M * value_noise3(np.c_[segment, pair, zeros], seed + 1701)
    across = signed_m - offset
    age = np.minimum(np.abs(across) / half_rate_m_yr / 1e6, MAX_SEA_FLOOR_AGE_MYR)
    beside = np.where(share < 0.5, segment - 1, segment + 1)
    offset_beside = TRANSFORM_OFFSET_M * value_noise3(np.c_[beside, pair, zeros], seed + 1701)
    age_beside = np.minimum(
        np.abs(signed_m - offset_beside) / half_rate_m_yr / 1e6, MAX_SEA_FLOOR_AGE_MYR
    )
    # Fracture zones are as prominent as the age contrast across them.
    jump = smoothstep(np.abs(offset - offset_beside) / (2 * TRANSFORM_OFFSET_M), 0.15, 0.6)
    jump = jump * smoothstep(rate_m_yr, *ULTRASLOW_M_YR)
    edge = np.minimum(share, 1 - share) * TRANSFORM_SPACING_M
    return RidgeFrame(
        age, across, along, rate_m_yr, pair, segment, edge, age > age_beside, jump, pole
    )


def _rms(x: F64) -> float:
    x = x[np.isfinite(x)]
    return float(np.std(x)) if len(x) else 0.0


def _unit(x: F64, mask: B) -> F64:
    """``x`` scaled to unit rms on ``mask`` (unchanged when that is zero)."""
    scale = _rms(x[mask]) if mask.any() else 0.0
    return x / scale if scale > 0 else x


def fabric_amplitude(rate_m_yr: F64) -> F64:
    """Earth's 24-160 km band rms (m) for a full rate (m/yr)."""
    return np.interp(
        np.log(np.maximum(rate_m_yr, 1e-3)), np.log(FABRIC_RATE_M_YR), FABRIC_RMS_M
    )


def _log_rate_share(rate_m_yr: F64) -> F64:
    low, high = np.log(FABRIC_RATE_M_YR)
    return np.clip((np.log(np.maximum(rate_m_yr, 1e-3)) - low) / (high - low), 0, 1)


def pair_rates(frame: RidgeFrame) -> F64:
    """Each node's pair's median full rate (m/yr)."""
    pairs, index = np.unique(frame.pair, return_inverse=True)
    order = np.argsort(index, kind="stable")
    bounds = np.searchsorted(index[order], np.arange(len(pairs) + 1))
    median = np.array([
        float(np.median(frame.rate_m_yr[order[bounds[k]:bounds[k + 1]]]))
        for k in range(len(pairs))
    ])
    return median[index]


def trace_field(frame: RidgeFrame, radius_m: float, spacing_m: float, sea_seed: int) -> tuple[
    F64, F64, F64
]:
    """Second-order discontinuity traces along the flow: (field, distance to the nearest
    trace in m, the 0..1 gate of curvature and rate).

    Trace k of a pair sits at (k + 0.5 + jitter) spacings along the pole coordinate,
    wanders with spreading distance, is on or off along the flow and varies in strength.
    The field sums every trace whose trough or crest reaches the node, so it is
    continuous wherever the frame is.
    """
    a, s, pr = frame.across_m, frame.along_m, frame.pair
    one = np.ones(len(a))
    spacing = TRACE_SPACING_M[0] + (TRACE_SPACING_M[1] - TRACE_SPACING_M[0]) * _log_rate_share(
        pair_rates(frame)
    )
    w = TRACE_WIDTH_SPACINGS * spacing_m
    # A trace more than ``slots`` slots away lies over 2.5 w beyond its crest at any
    # jitter and wander, so leaving it out moves the field by under 0.001.
    reach = TRACE_WANDER_M + (TRACE_CREST_AT + 2.5) * w
    slots = max(1, ceil(TRACE_JITTER - 0.5 + reach / TRACE_SPACING_M[0]))
    u = s / spacing
    k0 = np.floor(u)
    field = np.zeros(len(a))
    nearest = np.full(len(a), np.inf)
    for dk in range(-slots, slots + 1):
        k = k0 + dk
        jitter = TRACE_JITTER * value_noise3(np.c_[k + 0.5, pr, one * 0.3], sea_seed + 2141)
        wander = TRACE_WANDER_M * value_noise3(
            np.c_[a / TRACE_WANDER_SCALE_M, k * 0.73, pr + 0.5], sea_seed + 2142
        )
        d = s - ((k + 0.5 + jitter) * spacing + wander)
        nearest = np.minimum(nearest, np.abs(d))
        life = smoothstep(
            value_noise3(np.c_[np.abs(a) / TRACE_LIFE_M, k * 0.61, pr + 0.9], sea_seed + 2143),
            -0.1, 0.25,
        )
        strength = 0.6 + 0.4 * value_noise3(
            np.c_[a / TRACE_STRENGTH_SCALE_M, k * 0.37, pr + 1.3], sea_seed + 2144
        )
        base = 0.4 + 0.6 * (
            0.5 + 0.5 * value_noise3(np.c_[k + 0.5, pr, one * 1.7], sea_seed + 2145)
        )
        side = np.sign(value_noise3(np.c_[k + 0.5, pr, one * 2.9], sea_seed + 2146) + 1e-9)
        shape = np.exp(-((d / w) ** 2)) - TRACE_CREST * np.exp(
            -(((d - side * TRACE_CREST_AT * w) / w) ** 2)
        )
        field += base * life * strength * shape
    theta = s / radius_m
    curve = radius_m * np.abs(np.sin(theta)) / np.maximum(np.abs(np.cos(theta)), 1e-6)
    gate = smoothstep(curve, *CURVE_FADE_M) * smoothstep(
        frame.rate_m_yr, ULTRASLOW_M_YR[0], 1.5 * ULTRASLOW_M_YR[1]
    )
    return field * gate, nearest, gate


def fabric_unit(
    frame: RidgeFrame, radius_m: float, spacing_m: float, sea: B, sea_seed: int
) -> tuple[F64, F64]:
    """The fabric's shape at unit rms on ``sea``, and the distance to the nearest trace (m).

    Traces plus isochron-parallel hills at REMAINDER_SHARE of their rms; where the trace
    gate is off (tight curvature, ultraslow) an isotropic remainder takes over, lowered by
    OFF_LOWER; rough and smooth patches modulate the whole.
    """
    a, s, pr = frame.across_m, frame.along_m, frame.pair
    traces, nearest, gate = trace_field(frame, radius_m, spacing_m, sea_seed)
    traces = _unit(traces, sea & (gate > 0.5))
    hills = value_noise3(
        np.c_[a / HILL_ACROSS_M, s / HILL_ALONG_M, pr + 0.2], sea_seed + 2111
    ) + 0.4 * value_noise3(
        np.c_[1.5 * a / HILL_ACROSS_M, 1.5 * s / HILL_ALONG_M, pr + 0.4], sea_seed + 2112
    )
    hills = _unit(hills, sea)
    iso = value_noise3(np.c_[a / ISOTROPIC_M, s / ISOTROPIC_M, pr + 2.2], sea_seed + 2113)
    iso = _unit(iso, sea)
    share = REMAINDER_SHARE + (1 - REMAINDER_SHARE) * (1 - gate)
    remainder = gate * hills + (1 - gate) * (0.6 * hills + 0.8 * iso)
    field = traces + share * remainder * (1 - OFF_LOWER * (1 - gate))
    patch = PATCH_RANGE[0] + (PATCH_RANGE[1] - PATCH_RANGE[0]) * smoothstep(
        fbm3(np.c_[a / PATCH_M, s / PATCH_M, pr + 0.1], sea_seed + 2131, 2, 1.0), -0.35, 0.35
    )
    return _unit(patch * field, sea), nearest


def fracture_zones(frame: RidgeFrame, spacing_m: float) -> F64:
    """Depth (m, positive deeper) of the first-order fracture zones."""
    w = FZ_WIDTH_SPACINGS * spacing_m
    d = frame.edge_m
    trough = np.exp(-((d / w) ** 2)) * np.where(frame.older, 1.0, FZ_YOUNG_SHARE)
    ridge = frame.older * FZ_RIDGE_SHARE * np.exp(
        -(((d - FZ_RIDGE_AT_SPACINGS * spacing_m) / w) ** 2)
    )
    return frame.jump * FRACTURE_TROUGH_M * (trough - ridge)


def axial_relief(frame: RidgeFrame, spacing_m: float, nearest_trace_m: F64, sea_seed: int) -> F64:
    """Depth (m, positive deeper): a median valley with broken crests on slow ridges, a
    smooth high on fast ones."""
    x = np.abs(frame.across_m)
    vw = VALLEY_WIDTH_SPACINGS * spacing_m
    cw = CREST_AT_SPACINGS * spacing_m
    hw = HIGH_WIDTH_SPACINGS * spacing_m
    at_trace = np.exp(-((nearest_trace_m / (2.5 * spacing_m)) ** 2))
    ends = 1 + SEGMENT_END_DEEPENING * np.exp(-((frame.edge_m / (0.25 * TRANSFORM_SPACING_M)) ** 2))
    valley = VALLEY_M * np.clip(
        (VALLEY_GONE_M_YR - frame.rate_m_yr) / (VALLEY_GONE_M_YR - VALLEY_FULL_AT_M_YR), 0, 1
    )
    valley = valley * ends * (1 + AXIS_TRACE_DEEPENING * at_trace)
    # Rift mountains, broken along the axis on each side separately.
    side = np.sign(frame.across_m + 1e-9)
    broken = smoothstep(
        value_noise3(np.c_[frame.along_m / 45e3, side * 3.1, frame.pair], sea_seed + 2151),
        -0.3, 0.4,
    )
    crest = CREST_SHARE * broken * np.exp(-(((x - cw) / (1.3 * vw)) ** 2)) * (1 - 0.6 * at_trace)
    v = valley * (np.exp(-((x / vw) ** 2)) - crest)
    high = HIGH_M * smoothstep(frame.rate_m_yr, *HIGH_FROM_M_YR) * np.exp(-((x / hw) ** 2))
    high = high * (2 - ends) * (1 - AXIS_TRACE_DEEPENING * at_trace)
    return v - high


def seamounts(
    mesh: SphereMesh, frame: RidgeFrame, water: B, far: B, sea_seed: int
) -> tuple[F64, F64, F64]:
    """Height (m, positive up) of seamount edifices on the nodes of ``far``, their centres
    (unit vectors) and heights (m).

    Candidates are drawn over the whole sphere from the seed and kept where a province or
    the near-axis rule allows; chains extend along the flow (small circles about the pair's
    pole). ``far`` only picks which of the edifices stand, so an edifice depends on the
    seed and its own place: a wider shelf removes those under it and moves no other.
    Densities and provinces are measured over ``water``, which a shelf does not change.
    """
    xyz, radius = mesh.xyz, mesh.radius_m
    out = np.zeros(mesh.size)
    if not far.any():
        return out, np.zeros((0, 3)), np.zeros(0)
    tree = KDTree(xyz)
    blob = fbm3(xyz, sea_seed + 2162, 3, radius / PROVINCE_M)
    streak = value_noise3(
        np.c_[frame.along_m / PROVINCE_STREAK_M[0], frame.across_m / PROVINCE_STREAK_M[1],
              frame.pair * 0.37],
        sea_seed + 2163,
    )
    province = 0.5 * blob / max(float(np.std(blob[water])), 1e-9) + 0.5 * streak / max(
        float(np.std(streak[water])), 1e-9
    )
    cut = float(np.quantile(province[water], 1 - PROVINCE_SHARE))
    near_slow = (frame.age_myr < NEAR_AXIS_MYR) & (frame.rate_m_yr < NEAR_SLOW_M_YR)
    older = 0.5 + 0.5 * smoothstep(frame.age_myr, 20.0, 100.0)
    weight = np.where(near_slow, NEAR_SLOW_WEIGHT, older * smoothstep(province, cut, cut + 0.15))
    mean_weight = max(float(weight[water].mean()), MIN_MEAN_WEIGHT)
    old = frame.age_myr > 20
    old_share = float(weight[water & old].sum()) / max(float(weight[water].sum()), 1e-9)

    # A head is a lone edifice or the start of a chain, which only old floor carries.
    chains = CHAIN_SHARE / float(np.mean(CHAIN_LENGTH))
    heads = 1 - CHAIN_SHARE + chains
    chain_chance = chains / heads / max(old_share, 1e-9)
    # As many candidates as the emptiest accepted ocean needs: their number, and so every
    # draw, depends on the planet's size alone.
    sphere_1e6_km2 = 4 * np.pi * radius**2 / 1e12
    count = int(sphere_1e6_km2 * SEAMOUNT_PER_1E6_KM2 * heads / MIN_MEAN_WEIGHT)
    rng = np.random.default_rng(sea_seed + 2161)
    draws = rng.normal(size=(count, 3))
    draws /= np.linalg.norm(draws, axis=1)[:, None]
    nearest = np.asarray(tree.query(draws)[1], dtype=np.int64)
    keep = rng.random(count) < weight[nearest] * (MIN_MEAN_WEIGHT / mean_weight)
    chained = (rng.random(count) < chain_chance) & old[nearest]
    size = rng.random(count)

    def height(q: F64) -> F64:
        h0, h1 = SEAMOUNT_H_M
        return h0 * (1 - q * (1 - (h0 / h1) ** SEAMOUNT_H_EXPONENT)) ** (-1 / SEAMOUNT_H_EXPONENT)

    single = keep & ~chained
    centres: list[F64] = list(xyz[nearest[single]])
    heights: list[float] = list(height(size[single]))
    for candidate in np.flatnonzero(keep & chained):
        # A chain's own stream, so that no other chain can shift its draws.
        own = np.random.default_rng((sea_seed + 2161, int(candidate)))
        i = nearest[candidate]
        p = frame.pole[i] / np.linalg.norm(frame.pole[i])
        step = own.uniform(*CHAIN_STEP_M) / radius
        n = int(own.integers(*CHAIN_LENGTH))
        way = own.choice((-1.0, 1.0))
        r = xyz[i]
        # Rotation about the pair's pole: the small circle through r is the flow line.
        sine = np.sin(np.arccos(np.clip(r @ p, -1, 1)))
        turn = way * step / max(sine, 0.2)
        trend = own.uniform(0.6, 1.4)
        angle = 0.0
        for _ in range(n):
            angle += turn * own.uniform(0.5, 1.5)
            q = (
                r * np.cos(angle) + np.cross(p, r) * np.sin(angle)
                + p * (p @ r) * (1 - np.cos(angle))
            )
            across = np.cross(q, p)
            across /= max(float(np.linalg.norm(across)), 1e-9)
            q = q + across * own.normal(0, CHAIN_JITTER_M / radius)
            centres.append(q / np.linalg.norm(q))
            heights.append(float(height(own.random(1))[0]) * trend * own.uniform(0.5, 1.0))
    centre = np.array(centres).reshape(-1, 3)
    peak = np.array(heights)
    stands = far[np.asarray(tree.query(centre)[1], dtype=np.int64)]
    centre, peak = centre[stands], peak[stands]
    out = edifice_heights(mesh, tree, centre, peak)
    return out * far, centre, peak


def edifice_heights(mesh: SphereMesh, tree: KDTree, centre: F64, peak: F64) -> F64:
    """Height (m, up) of Gaussian edifices with centres ``centre`` (unit vectors) and
    heights ``peak`` (m): sigma SEAMOUNT_SIGMA_SPACINGS node spacings times (h / 2 km)^0.3,
    the largest edifice at each node. ``tree`` holds the mesh's nodes."""
    xyz, radius = mesh.xyz, mesh.radius_m
    out = np.zeros(mesh.size)
    sigma = SEAMOUNT_SIGMA_SPACINGS * mesh.spacing_m * (peak / 2000.0) ** 0.3
    for c, h, sg in zip(centre, peak, sigma, strict=True):
        idx = np.asarray(tree.query_ball_point(c, 3 * sg / radius), dtype=np.int64)
        if not len(idx):
            continue
        d = np.linalg.norm(xyz[idx] - c, axis=1) * radius
        out[idx] = np.maximum(out[idx], h * np.exp(-0.5 * (d / sg) ** 2))
    return out


def passive_weight(mesh: SphereMesh, water: B, trench_m: F64) -> F64:
    """0..1: how far a node lies from every trench deeper than PASSIVE_TRENCH_M."""
    trench = water & (trench_m > PASSIVE_TRENCH_M)
    if not trench.any():
        return np.ones(mesh.size)
    unit = mesh.xyz / np.linalg.norm(mesh.xyz, axis=1)[:, None]
    chord = np.asarray(KDTree(unit[trench]).query(unit)[0], dtype=np.float64)
    distance = 2 * mesh.radius_m * np.arcsin(np.clip(chord / 2, 0, 1))
    return smoothstep(distance, *PASSIVE_FROM_TRENCH_M)


def pond_weight(frame: RidgeFrame, past_m: F64, coast_m: F64, passive: F64) -> F64:
    """0..1 weight P of the plains: old floor and continental rises on passive floor."""
    old = smoothstep(frame.age_myr, *POND_AGE_MYR) * (1 - smoothstep(coast_m, *POND_COAST_M))
    rise = 0.9 * (1 - smoothstep(past_m, *POND_RISE_M))
    return np.maximum(old, rise) * passive


def plate_frame_relief(
    frame: RidgeFrame,
    mesh: SphereMesh,
    water: B,
    past_m: F64,
    coast_m: F64,
    trench_m: F64,
    sigma_m: F64,
    gate: F64,
    fracture_factor: F64,
    kept: F64,
    sea_seed: int,
) -> F64:
    """Depth to add (m, positive deeper) to the composed floor, in this order: the fabric
    (``sigma_m`` its rms) and fracture zones, filled to the pond level and draped, faded in
    by ``gate``; the axial relief beyond AXIS_PAST_M past the shelf edge; seamounts
    subtracted last. ``trench_m`` is the trenches' depth (for the passive weight),
    ``fracture_factor`` scales the fracture zones and ``kept`` the axial relief and
    seamounts (both 1 outside authored sea areas)."""
    spacing = mesh.spacing_m
    unit, nearest = fabric_unit(frame, mesh.radius_m, spacing, water, sea_seed)
    pond = pond_weight(frame, past_m, coast_m, passive_weight(mesh, water, trench_m))
    level = sigma_m * (POND_LEVEL[0] + (POND_LEVEL[1] - POND_LEVEL[0]) * pond)
    texture = sigma_m * unit + gate * fracture_factor * fracture_zones(frame, spacing)
    texture = np.minimum(texture, level)
    # Sediment drapes what stands above the fill: hills poke through, subdued.
    texture = np.where(
        texture < level, level + (texture - level) * (1 - POND_DRAPE * pond), texture
    )
    axial = axial_relief(frame, spacing, nearest, sea_seed) * (past_m > AXIS_PAST_M)
    mounts, _, _ = seamounts(
        mesh, frame, water, water & (past_m > SEAMOUNT_PAST_M), sea_seed
    )
    return np.where(water, gate * texture + kept * (axial - mounts), 0.0)
