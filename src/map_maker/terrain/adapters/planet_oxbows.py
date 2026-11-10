# pyright: reportMissingTypeStubs=false, reportUnknownMemberType=false
# pyright: reportUnknownVariableType=false, reportUnknownArgumentType=false
"""Oxbow lakes beside meandering rivers on regional maps (ADR-0127).

A meandering river cuts off its tightest bends, and the abandoned loops stay on
its floodplain as crescent lakes until sediment fills them. Along ten of
Earth's meandering rivers (ESA WorldCover 2021 water), a median 0.2 oxbows
(0.03-0.6) lie within 1.5 meander wavelengths of the channel per wavelength of
channel, a median 0.2-0.3 wavelengths from it; they are a median 9 channel
widths long and 0.4 wide, and in semi-arid climates few hold water.

Oxbows are drawn from a river's bends (``MeanderBends``): each bend, fixed to the
place by its landmark (``bend_keys``), holds one with a chance set by its channel
length, at a place and shape drawn from its identity, so every map that draws
the bend draws its oxbow. They are drawn as water lines, like the rivers.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray
from scipy.ndimage import distance_transform_edt
from scipy.special import jv, ndtri

from map_maker.terrain.adapters.planet_natural import (
    MEANDER_SWING_RAD,
    RiverLine,
    bend_keys,
    draw_paths,
    line_widths,
)
from map_maker.terrain.pipeline.planet_grid import hashed_uniform

F64 = NDArray[np.float64]
B = NDArray[np.bool_]

OXBOWS_PER_WAVELENGTH = 0.2  # oxbows per meander wavelength of channel (Earth's median)
OXBOW_TRIES = 5  # candidate places per bend; the first that fits is drawn
CHANNEL_WAVES = 11.0  # meander wavelength in channel widths (Leopold and Wolman 1960)
OXBOW_LENGTH_WIDTHS = 10.0  # median arc length, in channel widths
OXBOW_LENGTH_SPREAD = 0.65  # log spread of the arc length
OXBOW_LENGTH_RANGE = (4.0, 40.0)  # channel widths
OXBOW_TURN_RAD = (1.0, 1.9)  # the loop's turn from its apex to either end
OXBOW_WIDTH_SHARE = (0.3, 0.7)  # of the river's drawn width
OXBOW_END_WIDTH = 0.35  # ends, filling first, as a share of the middle's width
OXBOW_SHIFT_WAVES = 0.25  # down-valley shift from the bend's apex, in wavelengths
OXBOW_BELT_WAVES = 1.0  # reach beyond the bends' amplitude, in wavelengths
OXBOW_TILT_RAD = 0.35
OXBOW_WET = (0.2, 0.5)  # P/PET from which oxbows start to hold water, and all do
OXBOW_GAP = 0.5  # least gap to rivers and other oxbows, in river widths (at least a pixel)
OXBOW_STEP_PX = 0.5
OXBOW_SEED = 2213


@dataclass(frozen=True)
class Oxbow:
    """An oxbow lake a river's bend may hold."""

    path: F64  # (k, 2) points, in the river line's units
    width: F64  # (k,) width at each point, as a share of the river's drawn width
    at: int  # the river line's path point it lies beside, whose width it takes
    hold: float  # 0..1: it holds water where this is below the climate's wet share


def oxbow_bends(line: RiverLine) -> list[list[Oxbow]]:
    """Candidate oxbows beside a meandering river line, per bend that holds one.

    A bend (apex at a whole number of half-turns of its phase) holds an oxbow
    with chance OXBOWS_PER_WAVELENGTH times its channel length in wavelengths,
    half a wavelength over J0 of its swing, fading with the swing below the
    least bend's swing. Each of its OXBOW_TRIES candidates is a loop of the
    sine-generated curve, turning OXBOW_TURN_RAD each way from its apex,
    lognormally long in channel widths (a wavelength is CHANNEL_WAVES widths),
    tapering towards its partly filled ends, placed beside the valley line
    within the bends' amplitude plus OXBOW_BELT_WAVES wavelengths, its apex
    pointing away from the line.
    """
    bends = line.bends
    if bends is None:
        return []
    psi = bends.psi
    count = len(psi)
    first, last = int(np.ceil(psi[0] / np.pi)), int(np.floor(psi[-1] / np.pi))
    if last < first:
        return []
    apex = np.arange(first, last + 1, dtype=np.float64) * np.pi
    index = np.clip(np.searchsorted(psi, apex), 0, count - 1)
    key, turns = bend_keys(apex, bends.fixed, bends.marks)
    ident = (key.astype(np.uint64) << np.uint64(32)) + (turns + 2.0**31).astype(np.uint64)

    def draw(quantity: int) -> F64:
        return hashed_uniform(ident, OXBOW_SEED + quantity)

    # At the apex itself: the bend rate eases along the river, so the sample
    # after the apex would differ between maps that sample the river apart.
    omega = np.interp(apex, psi, bends.omega)
    wave = np.interp(apex, psi, bends.wavelength)
    chance = (
        OXBOWS_PER_WAVELENGTH * 0.5 / jv(0, omega)
        * np.clip(omega / MEANDER_SWING_RAD[0], 0.0, 1.0)
    )
    present = draw(0) < chance
    hold = draw(1)
    step = np.hypot(*np.diff(bends.valley, axis=0).T)
    along = np.concatenate(([0.0], np.cumsum(step)))
    amplitude = jv(1, omega) / (np.pi * jv(0, omega)) * wave
    out: list[list[Oxbow]] = []
    tries = []
    for t in range(OXBOW_TRIES):
        q = 2 + 8 * t
        z = ndtri(np.clip(draw(q), 1e-6, 1 - 1e-6))
        length = (wave / CHANNEL_WAVES) * np.clip(
            OXBOW_LENGTH_WIDTHS * np.exp(OXBOW_LENGTH_SPREAD * z), *OXBOW_LENGTH_RANGE
        )
        turn = OXBOW_TURN_RAD[0] + (OXBOW_TURN_RAD[1] - OXBOW_TURN_RAD[0]) * draw(q + 1)
        share = OXBOW_WIDTH_SHARE[0] + (OXBOW_WIDTH_SHARE[1] - OXBOW_WIDTH_SHARE[0]) * draw(q + 2)
        shift = (2 * draw(q + 3) - 1) * OXBOW_SHIFT_WAVES * wave
        offset = (2 * draw(q + 4) - 1) * (amplitude + OXBOW_BELT_WAVES * wave)
        tilt = (2 * draw(q + 5) - 1) * OXBOW_TILT_RAD
        tries.append((length, turn, share, shift, offset, tilt))
    for b in np.flatnonzero(present).tolist():
        candidates = []
        for length, turn, share, shift, offset, tilt in tries:
            j = int(np.clip(np.searchsorted(along, along[index[b]] + shift[b]), 0, count - 1))
            path, width = _loop(float(length[b]), float(turn[b]), float(share[b]))
            normal = bends.normal[j]
            tangent = np.array((normal[1], -normal[0]))
            c, s = np.cos(tilt[b]), np.sin(tilt[b])
            tangent, normal = c * tangent + s * normal, c * normal - s * tangent
            # The loop's apex lies at its least y: point it away from the valley line.
            away = -1.0 if offset[b] >= 0 else 1.0
            placed = (
                bends.valley[j] + bends.normal[j] * offset[b]
                + path[:, :1] * tangent + away * path[:, 1:] * normal
            )
            candidates.append(Oxbow(placed, width, j, float(hold[b])))
        out.append(candidates)
    return out


def _loop(length: float, turn: float, share: float) -> tuple[F64, F64]:
    """A loop of the sine-generated curve about its centroid, apex down, and its widths."""
    points = max(9, int(np.ceil(length / OXBOW_STEP_PX)) + 1)
    s = np.linspace(-length / 2, length / 2, points)
    mid = (s[1:] + s[:-1]) / 2
    theta = turn * np.sin(np.pi * mid / length)
    ds = s[1] - s[0]
    x = np.concatenate(([0.0], np.cumsum(np.cos(theta) * ds)))
    y = np.concatenate(([0.0], np.cumsum(np.sin(theta) * ds)))
    path = np.stack((x, y), axis=1)
    path -= path.mean(axis=0)
    width = share * (OXBOW_END_WIDTH + (1 - OXBOW_END_WIDTH) * np.cos(np.pi * s / length))
    return path, width


def wet_share(precipitation_mm: F64, pet_mm: F64) -> F64:
    """The share of oxbows that hold water, by P/PET (OXBOW_WET)."""
    low, high = OXBOW_WET
    ratio = precipitation_mm / np.maximum(pet_mm, 1.0)
    return np.clip((ratio - low) / (high - low), 0.0, 1.0)


def draw_oxbows(
    lines: list[RiverLine],
    width_px: F64,
    rivers: F64,
    room: B,
    wet: F64 | None = None,
    supersample: int = 2,
) -> F64:
    """Anti-aliased coverage (0..1) of the oxbow lakes beside meandering ``lines``.

    ``lines`` are in the pixels of ``rivers``, the drawn rivers' coverage, and
    ``width_px`` gives their drawn widths at their nodes. Oxbows lie only in
    ``room`` (such as land without lakes or ice) and hold water where their
    ``hold`` is below ``wet`` (``wet_share``; everywhere when None). A bend keeps
    the first of its candidates that lies in room and clears the rivers and the
    oxbows kept before it by OXBOW_GAP; larger rivers come first.
    """
    rows, columns = rivers.shape
    clear = np.asarray(distance_transform_edt(rivers < 0.25), dtype=np.float64)
    taken = np.zeros((rows, columns), dtype=bool)
    kept: list[tuple[F64, F64]] = []
    for line in lines:
        bends = oxbow_bends(line)
        if not bends:
            continue
        drawn = line_widths(line, width_px, len(line.path))
        for candidates in bends:
            for oxbow in candidates:
                river = float(drawn[oxbow.at])
                width = oxbow.width * river
                cells = np.floor(oxbow.path).astype(np.intp)
                c, r = cells[:, 0], cells[:, 1]
                inside = (r >= 0) & (r < rows) & (c >= 0) & (c < columns)
                if not inside.any():
                    break
                r, c, half = r[inside], c[inside], width[inside] / 2
                gap = max(1.0, OXBOW_GAP * river)
                centre = np.clip(np.floor(oxbow.path.mean(axis=0)).astype(np.intp), 0,
                                 (columns - 1, rows - 1))
                if wet is not None and oxbow.hold >= wet[centre[1], centre[0]]:
                    break  # this bend's oxbow is a dry scar
                if (
                    not room[r, c].all()
                    or np.any(clear[r, c] - half < gap)
                    or taken[r, c].any()
                ):
                    continue
                kept.append((oxbow.path, width))
                reach = int(np.ceil(float(half.max()) + gap))
                for dr in range(-reach, reach + 1):
                    for dc in range(-reach, reach + 1):
                        taken[np.clip(r + dr, 0, rows - 1), np.clip(c + dc, 0, columns - 1)] = True
                break
    return draw_paths(kept, (rows, columns), supersample)
