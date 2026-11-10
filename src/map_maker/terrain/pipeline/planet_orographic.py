# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Orographic rain below the moisture mesh (ADR-0125).

Moisture is carried on a coarse mesh whose relief resolves only ranges wider
than about a hundred kilometres. Over finer relief, air forced up windward slopes
condenses and rains out after a delay, and air descending in the lee dries out.
The linear theory of orographic precipitation (Smith and Barstad 2004) gives
that rain for a steady wind over a relief grid, in Fourier space:

    P(k, l) = Cw * i sigma h(k, l) / ((1 - i m Hw) (1 + i sigma tau_c) (1 + i sigma tau_f))

with sigma = U k + V l, Hw the moisture scale height and m the vertical
wavenumber of the moist airflow. The theory is solved on overlapping
tangent-plane patches, each with its own mean wind, and blended. Its response
changes the moisture mesh's precipitation by a factor whose mean over that
mesh's spacing is one, so the coarse budget and every coarser pattern hold.
"""

from __future__ import annotations

from collections.abc import Sequence
from math import ceil, pi

import numpy as np
from numpy.typing import NDArray
from scipy.ndimage import gaussian_filter, map_coordinates

from map_maker.terrain.pipeline.planet_mesh import (
    SphereMesh,
    fibonacci_nodes,
    mesh_search,
    sample_field,
)

type F64 = NDArray[np.float64]
type B = NDArray[np.bool_]

# Linear-theory constants. Fitted to CHELSA 1981-2010 annual precipitation over
# twelve ranges with relief smoothed as a 12 km mesh holds it (2026-11-10 report).
DELAY_S = 2000.0  # condensation and fallout times (tau_c = tau_f)
MOIST_STABILITY_HZ = 0.003  # moist buoyancy frequency
MOISTURE_SCALE_HEIGHT_M = 2500.0
# Rain-bearing flow crosses ranges at about 10 m/s, the speed the theory was
# fitted at. A patch's mean surface wind gives its direction; how steadily it
# blows from there, its speed against a belt at full strength, scales the gain.
RAIN_WIND_M_S = 10.0
GAIN_S_M = 2.8  # relative precipitation change per m/s of condensation-weighted ascent
DRIEST_SHADOW = 0.1  # a lee keeps at least this share of the precipitation
# Patches: centres this far apart, each blended over this radius, with this much
# upwind and downwind relief beyond it.
PATCH_SPACING_M = 600e3
PATCH_MARGIN_M = 200e3


def linear_response(relief: F64, step_m: float, east: float, north: float) -> F64:
    """Condensation-weighted ascent (m/s) over a relief grid (rows north to south).

    The Smith-Barstad transfer function with Cw = 1, for wind (``east``,
    ``north``) in m/s. The grid is padded with sea level to half its size on
    every side, so relief does not wrap round.
    """
    rows, cols = relief.shape
    pad = max(rows, cols) // 2
    padded = np.pad(relief, pad)
    ny, nx = padded.shape
    k = 2 * pi * np.fft.fftfreq(nx, step_m)[None, :]
    # A positive row step is a step south.
    ell = -2 * pi * np.fft.fftfreq(ny, step_m)[:, None]
    sigma = east * k + north * ell
    with np.errstate(divide="ignore", invalid="ignore"):
        msq = (MOIST_STABILITY_HZ**2 - sigma**2) / sigma**2 * (k**2 + ell**2)
        # Propagating waves (msq > 0) radiate energy upward; evanescent ones decay.
        m = np.where(msq >= 0, np.sign(sigma) * np.sqrt(np.abs(msq)), 1j * np.sqrt(np.abs(msq)))
    m = np.where(np.isfinite(m), m, 0.0)
    transfer = (
        1j * sigma
        / ((1 - 1j * m * MOISTURE_SCALE_HEIGHT_M) * (1 + 1j * sigma * DELAY_S) ** 2)
    )
    transfer[0, 0] = 0.0
    out = np.real(np.fft.ifft2(np.fft.fft2(padded) * transfer))
    return out[pad : pad + rows, pad : pad + cols]


def _frame(centre: F64) -> tuple[F64, F64]:
    up = np.array([0.0, 0.0, 1.0]) if abs(centre[2]) < 0.99 else np.array([1.0, 0.0, 0.0])
    east = np.cross(up, centre)
    east /= np.linalg.norm(east)
    return east, np.cross(centre, east)


def _plane_to_sphere(centre: F64, east: F64, north: F64, x: F64, y: F64, radius_m: float) -> F64:
    """Azimuthal equidistant plane coordinates (m) about ``centre`` to unit vectors."""
    rho = np.hypot(x, y)
    angle = rho / radius_m
    with np.errstate(divide="ignore", invalid="ignore"):
        scale = np.where(rho > 0, np.sin(angle) / rho, 0.0)
    return (
        np.cos(angle)[..., None] * centre
        + (scale * x)[..., None] * east
        + (scale * y)[..., None] * north
    )


def _sphere_to_plane(
    centre: F64, east: F64, north: F64, xyz: F64, radius_m: float
) -> tuple[F64, F64]:
    cos_angle = np.clip(xyz @ centre, -1.0, 1.0)
    angle = np.arccos(cos_angle)
    e, n = xyz @ east, xyz @ north
    norm = np.hypot(e, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        scale = np.where(norm > 0, angle * radius_m / norm, 0.0)
    return e * scale, n * scale


def orographic_factors(
    mesh: SphereMesh,
    relief_m: F64,
    land: B,
    winds: Sequence[F64],
    resolved_m: float,
    full_wind_m_s: float,
) -> list[F64]:
    """Factors on precipitation, one per surface wind (m/s, a 3-vector per node).

    ``relief_m`` is land relief (0 at sea); ``full_wind_m_s`` is the speed of a
    wind belt at full strength. Each factor averages one over land in Gaussians
    of ``resolved_m``, the moisture mesh's spacing: that mesh's own orographic
    rain follows relief only at several of its spacings, so the factor adds the
    windward and leeward contrast of ranges narrower than about three spacings.
    """
    radius = mesh.radius_m
    count = max(12, round(4 * pi * radius**2 / PATCH_SPACING_M**2))
    centres = fibonacci_nodes(count, seed=0, jitter=0.0)
    support = PATCH_SPACING_M
    half = support + PATCH_MARGIN_M
    step = mesh.spacing_m
    cells = ceil(2 * half / step)
    axis = (np.arange(cells, dtype=np.float64) + 0.5) * step - cells * step / 2
    gx: F64 = np.tile(axis, (cells, 1))
    gy: F64 = -gx.T  # rows north to south
    sigma_px = resolved_m / step
    tree = mesh_search(mesh)[0]
    totals = [np.zeros(mesh.size) for _ in winds]
    weights = np.zeros(mesh.size)
    landf = land.astype(np.float64)
    for centre in centres:
        nodes = np.asarray(
            tree.query_ball_point(centre, 2 * np.sin(support / radius / 2)), dtype=np.int64
        )
        if nodes.size == 0 or not land[nodes].any():
            continue
        east, north = _frame(centre)
        xyz = _plane_to_sphere(centre, east, north, gx, gy, radius).reshape(-1, 3)
        h = sample_field(mesh, xyz, relief_m).reshape(gx.shape)
        on_land = sample_field(mesh, xyz, landf).reshape(gx.shape) > 0.5
        h = np.where(on_land, np.maximum(h, 0.0), 0.0)
        x, y = _sphere_to_plane(centre, east, north, mesh.xyz[nodes], radius)
        distance = np.hypot(x, y)
        w = _wendland(distance / support)
        core = nodes[distance < support / 2]
        cols = (x + cells * step / 2) / step - 0.5
        rows = (cells * step / 2 - y) / step - 0.5
        for total, vector in zip(totals, winds, strict=True):
            mean = vector[core].mean(axis=0) if core.size else vector[nodes].mean(axis=0)
            u, v = float(mean @ east), float(mean @ north)
            speed = float(np.hypot(u, v))
            if speed <= 1e-6:
                total[nodes] += w
                continue
            ascent = linear_response(h, step, RAIN_WIND_M_S * u / speed, RAIN_WIND_M_S * v / speed)
            steadiness = min(speed / full_wind_m_s, 1.0)
            factor = np.maximum(DRIEST_SHADOW, 1 + GAIN_S_M * steadiness * ascent)
            mask = on_land.astype(np.float64)
            mean_factor = gaussian_filter(factor * mask, sigma_px, mode="constant") / np.maximum(
                gaussian_filter(mask, sigma_px, mode="constant"), 1e-9
            )
            relative = np.where(on_land, factor / np.maximum(mean_factor, 1e-9), 1.0)
            total[nodes] += w * map_coordinates(relative, (rows, cols), order=1, mode="nearest")
        weights[nodes] += w
    return [np.where(weights > 0, total / np.maximum(weights, 1e-12), 1.0) for total in totals]


def _wendland(r: F64) -> F64:
    t = np.clip(1 - r, 0, 1)
    return t**4 * (4 * r + 1)
